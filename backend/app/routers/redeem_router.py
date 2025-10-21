from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime
from decimal import Decimal

from .. import models
from ..db import AsyncSessionLocal
from ..models import Redeem, TransactionLog
from ..schemas import RedeemRequest, RedeemResponse, RedeemApproveRequest
from app.blockchain import client as bc_client
import traceback

router = APIRouter()

# 依赖注入数据库
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


@router.post("/redeem", response_model=RedeemResponse)
async def create_redeem(req: RedeemRequest, db: AsyncSession = Depends(get_db)):
    """用户发起赎回请求"""
    redeem = Redeem(
        user_id=req.user_id,
        from_address=req.from_address,
        bank_account=req.bank_account,
        amount=Decimal(req.amount),
        status=models.RedeemStatus.requested
    )
    db.add(redeem)
    await db.commit()
    await db.refresh(redeem)

    # 记录日志
    log = TransactionLog(
        tx_hash=None,
        action="redeem_request",
        reference_id=redeem.id,
        detail={"user_id": req.user_id, "amount": str(req.amount)}
    )
    db.add(log)
    await db.commit()

    return redeem


@router.get("/redeems/{redeem_id}", response_model=RedeemResponse)
async def get_redeem(redeem_id: int, db: AsyncSession = Depends(get_db)):
    """查看赎回记录"""
    result = await db.execute(select(Redeem).where(Redeem.id == redeem_id))
    redeem = result.scalar_one_or_none()
    if not redeem:
        raise HTTPException(status_code=404, detail="Redeem not found")
    return redeem


@router.post("/redeem/approve/{redeem_id}", response_model=RedeemResponse)
async def approve_redeem(redeem_id: int, req: RedeemApproveRequest, db: AsyncSession = Depends(get_db)):
    """管理员审批通过后执行 burn"""
    result = await db.execute(select(Redeem).where(Redeem.id == redeem_id))
    redeem = result.scalar_one_or_none()
    if not redeem:
        raise HTTPException(status_code=404, detail="Redeem not found")
    if redeem.status != models.RedeemStatus.requested:
        raise HTTPException(status_code=400, detail="Redeem not in requested state")

    # 执行链上burn
    try:
        tx_hash = bc_client.burn(redeem.from_address, redeem.amount)
        print(f'burn result,hash , {tx_hash}')
        redeem.tx_hash = tx_hash
        redeem.status = models.RedeemStatus.submitted

        redeem.admin_id = req.admin_id
        redeem.admin_address = req.admin_address
        redeem.approved_at = datetime.utcnow()
        await db.commit()
    except Exception as e:
        redeem.status = "failed"
        await db.commit()
          # 打印完整异常堆栈
        print("=== 完整异常堆栈 ===")
        traceback.print_exc()  # 直接打印到控制台
        
        # 或者获取堆栈字符串
        error_details = traceback.format_exc()
        print(f"完整错误信息: {error_details}")
        raise HTTPException(status_code=500, detail=f"burn failed: {str(e)}")

    # 记录日志
    log = TransactionLog(
        tx_hash=redeem.tx_hash,
        action="redeem_burn_submitted",
        reference_id=redeem.id,
        detail={"admin": req.admin_id,"from": redeem.from_address, "amount": str(redeem.amount)}
    )
    db.add(log)
    await db.commit()

    return redeem


# @router.post("/redeem/confirm_chain_tx/{redeem_id}")
# async def confirm_chain_tx(redeem_id: int, db: AsyncSession = Depends(get_db)):
#     """由 webhook 或人工确认 burn 成功"""
#     result = await db.execute(select(Redeem).where(Redeem.id == redeem_id))
#     redeem = result.scalar_one_or_none()
#     if not redeem:
#         raise HTTPException(status_code=404, detail="Redeem not found")

#     redeem.status = models.RedeemStatus.completed
#     await db.commit()
#     return {"redeem_id": redeem.id, "status": "completed"}




@router.get("/redeems", response_model=list)
async def list_redeems(limit: int = 100, db: AsyncSession = Depends(get_db)):
    """列出最近的赎回记录"""
    result = await db.execute(
        select(models.Redeem).order_by(models.Redeem.created_at.desc()).limit(limit)
    )
    rows = result.scalars().all()
    return [r.__dict__ for r in rows]