from fastapi import APIRouter, HTTPException, Depends # type: ignore
from decimal import Decimal
from .schemas import DepositCreate  # existing
from .schemas import MintRequest  # 如果你已有 schemas 可并入；否则见后面 schema 增补
from .auth import verify_signed_message
# from .services import create_deposit_and_mint, create_redeem
from .db import AsyncSessionLocal
from . import models
from sqlalchemy.future import select # type: ignore
# from .blockchain import Blockchain
from .config import settings
from app.blockchain import client as bc_client


router = APIRouter()


@router.post("/deposit")
async def create_deposit(payload: DepositCreate):
    async with AsyncSessionLocal() as session:
        deposit = models.Deposit(
            user_id=payload.user_id,
            fiat_amount=Decimal(payload.fiat_amount),
            status=models.DepositStatus.pending,
            extra_info={"to_address": payload.to_address}
        )
        session.add(deposit)
        await session.commit()
        await session.refresh(deposit)
    return {"deposit_id": deposit.id, "status": deposit.status.value}


# backend/app/routers/mint_router.py (示例 approve)
@router.post("/mint/approve/{mint_id}")
async def approve_mint(mint_id: int, payload: dict):
    # payload: { admin_address, timestamp, signature }
    async with AsyncSessionLocal() as session:
        mint = await session.get(models.Mint, mint_id)
        if not mint:
            raise HTTPException(404, "record not found")
        # (optional) verify signature here...
        # submit chain tx
        txh = bc_client.mint(mint.to_address, mint.amount)   # bc_client 应返回 tx_hash
        mint.tx_hash = txh
        mint.status = models.MintStatus.submitted
        await session.commit()
        await session.refresh(mint)
        # create log...
    return {"mint_id": mint.id, "status": mint.status.value, "tx_hash": mint.tx_hash}



# POST /mint (管理员签名授权)
# 请求体示例: { "admin_address":"0x..", "to_address":"0x..", "amount":"100", "timestamp": 169xxx, "signature":"0x..." }
# @router.post("/mint")
# async def mint_signed(req: MintRequest):
#     # 构造签名字串（和签名者约定的格式）
#     message = f"{req.admin_address}|{req.to_address}|{str(req.amount)}|{req.timestamp}"
#     if not verify_signed_message(message, req.signature, req.admin_address):
#         raise HTTPException(status_code=401, detail="invalid signature")
#     # 直接创建 deposit + mint request in DB
#     dep, m = await create_deposit_and_mint("admin", Decimal(req.amount), req.to_address)
#     return {"mint_id": m.id, "deposit_id": dep.id}


# GET /mints/{id}
@router.get("/mints/{mint_id}")
async def get_mint(mint_id: int):
    async with AsyncSessionLocal() as session:
        res = await session.execute(select(models.Mint).where(models.Mint.id == mint_id))
        m = res.scalars().first()
        if not m:
            raise HTTPException(status_code=404, detail="not found")
        return {
            "id": m.id,
            "deposit_id": m.deposit_id,
            "to_address": m.to_address,
            "amount": str(m.amount),
            "status": m.status.value,
            "tx_hash": m.tx_hash
        }