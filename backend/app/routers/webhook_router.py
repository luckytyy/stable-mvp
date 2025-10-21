# backend/app/routers/webhook_router.py
from fastapi import APIRouter, HTTPException, Request
from ..services.withdraw_service import finalize_withdraw, mark_withdraw_confirm
from pydantic import BaseModel
import logging
from decimal import Decimal
from .. import models
from ..db import AsyncSessionLocal


logger = logging.getLogger(__name__)
router = APIRouter()

class BankNotify(BaseModel):
    withdraw_id: int
    status: str   # "accepted" | "completed" | "failed"
    provider_info: dict = {}


@router.post("/webhook/bank_deposit")
async def bank_deposit(payload: dict):
    """
    payload: { user_id, amount, to_address, deposit_id (optional) }
    This endpoint simulates bank confirmation of payment.
    """
    user_id = payload.get("user_id")
    amount = Decimal(payload.get("amount"))
    to_address = payload.get("to_address")
    deposit_id = payload.get("deposit_id")

    async with AsyncSessionLocal() as session:
        if deposit_id:
            dep = await session.get(models.Deposit, int(deposit_id))
            if not dep:
                raise HTTPException(status_code=404, detail="deposit not found")
            dep.status = models.DepositStatus.confirmed
            await session.commit()
            await session.refresh(dep)
        else:
            # Create deposit and immediately confirm (if caller didn't create one)
            dep = models.Deposit(user_id=user_id, fiat_amount=amount, status=models.DepositStatus.confirmed, extra_info={"to_address": to_address})
            session.add(dep)
            await session.commit()
            await session.refresh(dep)

        # create mint request
        mint = models.Mint(deposit_id=dep.id, to_address=to_address, amount=amount, status=models.MintStatus.requested)
        session.add(mint)
        await session.commit()
        await session.refresh(mint)

        # log
        tlog = models.TransactionLog(tx_hash=None, action="deposit_confirmed_and_mint_requested", reference_id=mint.id, detail={"deposit_id": dep.id})
        session.add(tlog)
        await session.commit()

    return {"deposit_id": dep.id, "mint_id": mint.id, "mint_status": mint.status.value}


@router.post("/webhook/chain_tx")
async def chain_tx(payload: dict):
    """
    通用链上交易结果回调：
    payload = {
        "tx_hash": "0xabc...",
        "status": 1,   # 1=success, 0=failed
        "mint_id": 123,    # optional
        "redeem_id": 456   # optional
    }
    """
    status = int(payload.get("status"))
    txh = payload.get("tx_hash")
    mint_id = payload.get("mint_id")
    redeem_id = payload.get("redeem_id")

    async with AsyncSessionLocal() as session:
        if mint_id:
            m = await session.get(models.Mint, int(mint_id))
            if not m:
                raise HTTPException(404, "mint not found")

            dep = await session.get(models.Deposit, m.deposit_id)
            if status == 1:
                m.status = models.MintStatus.confirmed
                dep.status = models.DepositStatus.minted
            else:
                m.status = models.MintStatus.failed
                dep.status = models.DepositStatus.failed
            await session.commit()
            return {"ok": True, "type": "mint", "status": m.status.value}

        elif redeem_id:
            r = await session.get(models.Redeem, int(redeem_id))
            if not r:
                raise HTTPException(404, "redeem not found")

            if status == 1:
                r.status = models.RedeemStatus.confirmed
            else:
                r.status = models.RedeemStatus.failed
            await session.commit()
            return {"ok": True, "type": "redeem", "status": r.status.value}

        else:
            raise HTTPException(400, "Missing mint_id or redeem_id")


# class WithdrawStatus(str, enum.Enum):
#     pending = "pending"
#     confirmed = "confirmed"
#     completed = "completed"
#     failed = "failed"

@router.post("/webhook/bank_transfer")
async def bank_transfer(payload: BankNotify):
    """
    银行出金通道回调：
    - accepted：银行系统已受理
    - completed：银行确认出金成功
    - failed：银行出金失败
    """
    wid = payload.withdraw_id
    try:
        if payload.status == "accepted":
            w = await mark_withdraw_confirm(wid, provider_tx=payload.provider_info)
            return {"withdraw_id": w.id, "status": w.status.value}
        elif payload.status == "completed":
            w = await finalize_withdraw(wid, success=True, provider_info=payload.provider_info)
            return {"withdraw_id": w.id, "status": w.status.value}
        elif payload.status == "failed":
            w = await finalize_withdraw(wid, success=False, provider_info=payload.provider_info)
            return {"withdraw_id": w.id, "status": w.status.value}
        else:
            raise HTTPException(status_code=400, detail="unknown status")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
