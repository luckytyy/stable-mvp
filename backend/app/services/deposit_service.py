# backend/app/services/deposit_service.py
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models import Deposit, Mint, MintStatus, TransactionLog,DepositStatus
from ..db import AsyncSessionLocal
from ..blockchain import client as bc_client
import traceback

async def create_deposit_and_mint(user_id: str, fiat_amount: Decimal, to_address: str):
    """
    Create deposit record and immediately try to mint on-chain.
    """
    async with AsyncSessionLocal() as session:
        # Create deposit record
        deposit = Deposit(
            user_id=user_id,
            fiat_amount=fiat_amount,
            status=DepositStatus.confirmed
        )
        session.add(deposit)
        await session.commit()
        await session.refresh(deposit)

        # Create mint request
        mint = Mint(
            deposit_id=deposit.id,
            to_address=to_address,
            amount=fiat_amount,
            status=MintStatus.requested
        )
        session.add(mint)
        await session.commit()
        await session.refresh(mint)

        # Log deposit/mint request
        log = TransactionLog(
            tx_hash=None, 
            action="deposit_and_mint_request", 
            reference_id=mint.id, 
            detail={
                "user_id": user_id,
                "fiat_amount": str(fiat_amount),
                "to_address": to_address
            }
        )
        session.add(log)
        await session.commit()

        # Try mint on chain
        try:
            tx_hash = bc_client.mint(to_address, fiat_amount)
            mint.tx_hash = tx_hash
            mint.status = MintStatus.submitted
            await session.commit()

            # Wait for receipt
            receipt = bc_client.get_receipt(tx_hash)
            if receipt and getattr(receipt, "status", 0) == 1:
                mint.status = MintStatus.confirmed
            else:
                mint.status = MintStatus.failed
            await session.commit()

            # Add transaction log
            tlog = TransactionLog(
                tx_hash=tx_hash,
                action="mint_onchain",
                reference_id=mint.id,
                detail={"receipt_status": getattr(receipt, "status", None)}
            )
            session.add(tlog)
            await session.commit()

        except Exception as e:
            mint.status = MintStatus.failed
            await session.commit()
            tlog = TransactionLog(
                tx_hash=None,
                action="mint_failed",
                reference_id=mint.id,
                detail={
                    "error": str(e),
                    "trace": traceback.format_exc()
                }
            )
            session.add(tlog)
            await session.commit()
            raise

        await session.refresh(mint)
        await session.refresh(deposit)
        return deposit, mint