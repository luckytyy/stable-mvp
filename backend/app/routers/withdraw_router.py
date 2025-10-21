# backend/app/routers/withdraw_router.py
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db import AsyncSessionLocal
from app import models
from app.models import Withdraw, WithdrawStatus, TransactionLog
from app.schemas import WithdrawResponse,WithdrawRequest
from decimal import Decimal

router = APIRouter()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


@router.post("/withdraw", response_model=WithdrawResponse)
async def create_withdraw(req: WithdrawRequest):
    async with AsyncSessionLocal() as session:
        redeem = await session.get(models.Redeem, req.redeem_id)
        if not redeem or redeem.status != models.RedeemStatus.confirmed:
            raise HTTPException(status_code=400, detail="Redeem not confirmed yet")

        withdraw = models.Withdraw(
            redeem_id=redeem.id,
            user_id=redeem.user_id,  # 从 redeem 继承 user_id
            amount=Decimal(req.amount),
            bank_account=req.bank_account,
            bank_name=req.bank_name,
            beneficiary_name=req.beneficiary_name,
            status=models.WithdrawStatus.pending,
            provider_info={}
        )
        session.add(withdraw)
        await session.commit()
        await session.refresh(withdraw)

        # 记录日志
        log = models.TransactionLog(
            tx_hash=None,
            action="withdraw_requested",
            reference_id=withdraw.id,
            detail={
                "redeem_id": redeem.id, 
                "amount": str(req.amount),
                "bank_account": req.bank_account
            },
        )
        session.add(log)
        await session.commit()

    # 返回时使用别名映射
    return WithdrawResponse(
        withdraw_id=withdraw.id,  # 使用别名
        status=withdraw.status.value,
        amount=withdraw.amount,
        bank_account=withdraw.bank_account,
        bank_name=withdraw.bank_name,
        beneficiary_name=withdraw.beneficiary_name,
        created_at=withdraw.created_at
    )

# 1️⃣ 查询提现记录
@router.get("/withdraws/{wid}", response_model=WithdrawResponse)
async def get_withdraw(wid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Withdraw).where(Withdraw.id == wid))
    w = result.scalars().first()
    if not w:
        raise HTTPException(status_code=404, detail="Withdraw not found")
    return w


# 2️⃣ 银行确认打款（人工触发）
@router.post("/withdraw/confirm/{withdraw_id}")
async def confirm_withdraw(withdraw_id: int):
    """模拟银行打款确认"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Withdraw).where(Withdraw.id == withdraw_id))
        withdraw = result.scalars().first()
        if not withdraw:
            raise HTTPException(status_code=404, detail="Withdraw not found")

        if withdraw.status != WithdrawStatus.pending:
            raise HTTPException(status_code=400, detail=f"Invalid status: {withdraw.status}")

        withdraw.status = WithdrawStatus.confirmed
        await session.commit()

        log = TransactionLog(
            action="withdraw_confirmed",
            reference_id=withdraw.id,
            detail={"amount": str(withdraw.amount)}
        )
        session.add(log)
        await session.commit()

    return {"withdraw_id": withdraw.id, "status": withdraw.status}


# # 3️⃣ webhook 模拟银行完成打款
# @router.post("/webhook/bank_transfer")
# async def webhook_bank_transfer(payload: dict):
#     """
#     模拟银行最终打款完成回调：
#     {"withdraw_id": 1, "status": "success"}
#     """
#     wid = payload.get("withdraw_id")
#     status = payload.get("status")

#     async with AsyncSessionLocal() as session:
#         result = await session.execute(select(Withdraw).where(Withdraw.id == wid))
#         withdraw = result.scalars().first()
#         if not withdraw:
#             raise HTTPException(status_code=404, detail="Withdraw not found")

#         if status == "success":
#             withdraw.status = WithdrawStatus.completed
#         else:
#             withdraw.status = WithdrawStatus.failed

#         await session.commit()

#         log = TransactionLog(
#             action="bank_transfer_callback",
#             reference_id=withdraw.id,
#             detail={"bank_status": status}
#         )
#         session.add(log)
#         await session.commit()

#     return {"withdraw_id": withdraw.id, "final_status": withdraw.status}
