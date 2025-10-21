# from .db import AsyncSessionLocal
# from . import models
# from decimal import Decimal
# from sqlalchemy.future import select # type: ignore
# from .blockchain import Blockchain

# bc = Blockchain()

# async def create_deposit_and_mint(user_id: str, fiat_amount: Decimal, to_address: str):
#     """
#     在 DB 中创建 deposit & mint 记录，返回两者
#     """
#     async with AsyncSessionLocal() as session:
#         dep = models.Deposit(user_id=user_id, fiat_amount=fiat_amount, status=models.DepositStatus.confirmed, extra_info={"to_address": to_address})
#         session.add(dep)
#         await session.commit()
#         await session.refresh(dep)

#         m = models.Mint(deposit_id=dep.id, to_address=to_address, amount=fiat_amount, status=models.MintStatus.requested)
#         session.add(m)
#         await session.commit()
#         await session.refresh(m)

#         # 记录交易日志
#         log = models.TransactionLog(tx_hash=None, action="deposit", reference_id=dep.id, detail={"fiat": str(fiat_amount), "to_address": to_address})
#         session.add(log)
#         await session.commit()

#         return dep, m

# async def create_redeem(user_id: str, from_address: str, amount):
#     async with AsyncSessionLocal() as session:
#         r = models.Redeem(user_id=user_id, from_address=from_address, amount=amount, status=models.RedeemStatus.requested)
#         session.add(r)
#         await session.commit()
#         await session.refresh(r)
#         # log
#         log = models.TransactionLog(tx_hash=None, action="redeem", reference_id=r.id, detail={"amount": str(amount), "from": from_address})
#         session.add(log)
#         await session.commit()
#         return r
