# # backend/app/services/redeem_service.py
# from decimal import Decimal
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy import select
# from ..models import Redeem, RedeemStatus, TransactionLog
# from ..db import AsyncSessionLocal
# from app.blockchain import client as bc_client
# import traceback

# async def create_redeem(user_id: str, from_address: str, amount: Decimal) -> Redeem:
#     """
#     Create redeem request and immediately try to burn on-chain.
#     Updates redeem.status and tx_hash accordingly.
#     """
#     async with AsyncSessionLocal() as session:
#         r = Redeem(user_id=user_id, from_address=from_address, amount=amount, status=RedeemStatus.requested)
#         session.add(r)
#         await session.commit()
#         await session.refresh(r)

#         # log deposit/redeem request
#         log = TransactionLog(tx_hash=None, action="redeem_request", reference_id=r.id, detail={"from": from_address, "amount": str(amount)})
#         session.add(log)
#         await session.commit()

#         # try burn on chain
#         try:
#             txh = bc_client.burn(from_address, amount)
#             # record tx hash and status
#             r.tx_hash = txh
#             r.status = RedeemStatus.processed
#             session.add(r)
#             await session.commit()
#             # wait for receipt synchronously (acceptable here in worker-like usage)
#             receipt = bc_client.get_receipt(txh)
#             if receipt and getattr(receipt, "status", 0) == 1:
#                 r.status = RedeemStatus.completed
#             else:
#                 r.status = RedeemStatus.failed
#             session.add(r)
#             await session.commit()
#             # add transaction log
#             tlog = TransactionLog(tx_hash=txh, action="redeem_onchain", reference_id=r.id, detail={"receipt": {"status": getattr(receipt,"status", None)}})
#             session.add(tlog)
#             await session.commit()
#         except Exception as e:
#             # mark failed
#             r.status = RedeemStatus.failed
#             session.add(r)
#             await session.commit()
#             tlog = TransactionLog(tx_hash=None, action="redeem_failed", reference_id=r.id, detail={"error": str(e), "trace": traceback.format_exc()})
#             session.add(tlog)
#             await session.commit()
#         # refresh and return
#         await session.refresh(r)
#         return r
