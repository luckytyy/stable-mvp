# backend/app/worker.py  (完整替换或合并)
import asyncio
from .db import AsyncSessionLocal
from . import models
from sqlalchemy.future import select
from .blockchain import client as bc_client
import time

POLL_SECONDS = 3

# 注释掉 轮询 requested 状态的 mint 自动执行上链，将来改为小金额可以自动执行，大的金额，需要管理员审批

# async def worker_loop():
#     # idle if blockchain not configured
#     if not bc_client.token or not bc_client.account:
#         print("worker idle: token/acc missing")
#         return

#     while True:
#         async with AsyncSessionLocal() as session:
#             # process pending mints (existing logic)
#             q = await session.execute(select(models.Mint).where(models.Mint.status == models.MintStatus.requested))
#             for m in q.scalars().all():
#                 try:
#                     txh = bc_client.mint(m.to_address, m.amount)
#                     m.tx_hash = txh
#                     m.status = models.MintStatus.submitted
#                     session.add(m)
#                     await session.commit()
#                     receipt = bc_client.get_receipt(txh)
#                     if receipt and getattr(receipt, "status", 0) == 1:
#                         m.status = models.MintStatus.confirmed
#                     else:
#                         m.status = models.MintStatus.failed
#                     session.add(m)
#                     await session.commit()
#                     # log transaction
#                     t = models.TransactionLog(tx_hash=txh, action="mint", reference_id=m.id, detail={"to":m.to_address, "amount": str(m.amount)})
#                     session.add(t)
#                     await session.commit()
#                 except Exception as e:
#                     print("mint error", e)
#                     m.status = models.MintStatus.failed
#                     session.add(m)
#                     await session.commit()

#             # process redeem requests (if you prefer worker to burn instead of immediate create_redeem)
#             q2 = await session.execute(select(models.Redeem).where(models.Redeem.status == models.RedeemStatus.requested))
#             for r in q2.scalars().all():
#                 try:
#                     # attempt burn onchain
#                     txh = bc_client.burn(r.from_address, r.amount)
#                     r.tx_hash = txh
#                     r.status = models.RedeemStatus.processed
#                     session.add(r)
#                     await session.commit()
#                     receipt = bc_client.get_receipt(txh)
#                     if receipt and getattr(receipt, "status", 0) == 1:
#                         r.status = models.RedeemStatus.completed
#                     else:
#                         r.status = models.RedeemStatus.failed
#                     session.add(r)
#                     await session.commit()
#                     # log
#                     t = models.TransactionLog(tx_hash=txh, action="redeem", reference_id=r.id, detail={"from": r.from_address, "amount": str(r.amount)})
#                     session.add(t)
#                     await session.commit()
#                 except Exception as e:
#                     print("redeem error", e)
#                     r.status = models.RedeemStatus.failed
#                     session.add(r)
#                     await session.commit()

#         await asyncio.sleep(POLL_SECONDS)

# # function to start worker on FastAPI startup (you already have similar)
# async def start_worker():
#     loop = asyncio.get_event_loop()
#     loop.create_task(worker_loop())
