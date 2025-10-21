# backend/app/services/withdraw_service.py
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from ..db import AsyncSessionLocal
from ..models import Withdraw, WithdrawStatus, Redeem, RedeemStatus, TransactionLog
import logging
import traceback

logger = logging.getLogger(__name__)

async def create_withdraw(redeem_id: int, beneficiary_info: dict):
    """
    Create a withdraw request associated with an existing redeem (redeem must be completed/confirmed on-chain).
    beneficiary_info: dict containing details like { "bank_account": "...", "bank_name": "...", "reference": "..." }
    """
    async with AsyncSessionLocal() as session:
        # validate redeem exists and is confirmed/completed
        r = await session.get(Redeem, redeem_id)
        if not r:
            raise ValueError("redeem not found")
        # Only allow withdraw if redeem is at least processed/confirmed/completed
        if r.status not in (RedeemStatus.confirmed):
            raise ValueError("redeem not ready for withdraw")

        w = Withdraw(
            redeem_id=redeem_id,
            amount=r.amount,
            beneficiary=beneficiary_info,
            status=WithdrawStatus.requested
        )
        session.add(w)
        await session.commit()
        await session.refresh(w)

        # write audit log
        t = TransactionLog(tx_hash=None, action="withdraw_request", reference_id=w.id,
                           detail={"redeem_id": redeem_id, "beneficiary": beneficiary_info, "amount": str(r.amount)})
        session.add(t)
        await session.commit()

        # optionally mark redeem as processed->pending-withdraw
        r.status = RedeemStatus.processed
        session.add(r)
        await session.commit()

        return w

async def mark_withdraw_confirm(withdraw_id: int, provider_tx: dict = None):
    """When bank provider accepted the withdraw and returned a provider id."""
    async with AsyncSessionLocal() as session:
        w = await session.get(Withdraw, withdraw_id)
        if not w:
            raise ValueError("withdraw not found")
        w.status = WithdrawStatus.confirmed
        if provider_tx:
            w.provider_info = provider_tx
        session.add(w)
        await session.commit()
        # log
        t = TransactionLog(tx_hash=None, action="withdraw_pending", reference_id=w.id, detail={"provider": provider_tx})
        session.add(t)
        await session.commit()
        return w

async def finalize_withdraw(withdraw_id: int, success: bool, provider_info: dict = None):
    """
    Called by webhook when bank notifies success/failure.
    - success True -> status completed
    - success False -> status failed
    Also updates Redeem status if needed.
    """
    async with AsyncSessionLocal() as session:
        w = await session.get(Withdraw, withdraw_id)
        if not w:
            raise ValueError("withdraw not found")

        if success:
            w.status = WithdrawStatus.completed
        else:
            w.status = WithdrawStatus.failed

        if provider_info:
            w.provider_info = provider_info

        session.add(w)
        await session.commit()

        # update redeem status if needed
        r = await session.get(Redeem, w.redeem_id)
        if r:
            if success:
                r.status = RedeemStatus.completed
            else:
                r.status = RedeemStatus.requested  # or failed; choose business logic
            session.add(r)
            await session.commit()

        # log transaction
        t = TransactionLog(tx_hash=None, action="withdraw_finalized", reference_id=w.id,
                           detail={"success": success, "provider_info": provider_info})
        session.add(t)
        await session.commit()
        return w
