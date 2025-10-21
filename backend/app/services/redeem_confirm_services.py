# # backend/app/services/redeem_confirm_service.py
# from web3 import Web3
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy import select
# from ..models import Redeem, RedeemStatus
# from ..db import AsyncSessionLocal
# from ..config import settings
# import json
# import asyncio
# import logging
# import eth_account



# logger = logging.getLogger(__name__)



# 暂时注释掉全部类； todo 2025年10月16日16:45:26  改为人工调用；


# async def confirm_redeem_signatures():
#     """
#     后台轮询链上 burn 事件，并对有效赎回生成签名确认
#     """
#     w3 = Web3(Web3.HTTPProvider(settings.ETH_NODE_URL))
#     contract_abi = json.load(open(settings.ABI_PATH))
#     contract = w3.eth.contract(address=Web3.to_checksum_address(settings.TOKEN_ADDRESS), abi=contract_abi)
#     private_key = settings.PRIVATE_KEY
#     signer = eth_account.Account.from_key(private_key)
#     logger.info(f"签名者地址: {signer.address}")

#     processed_txs = set()

#     while True:
#         try:
#             # 查询 Redeem 状态为 processed 的记录
#             async with AsyncSessionLocal() as session:
#                 result = await session.execute(select(Redeem).where(Redeem.status == RedeemStatus.submitted))
#                 redeems = result.scalars().all()

#                 for r in redeems:
#                     if r.tx_hash in processed_txs:
#                         continue
#                     tx_receipt = w3.eth.get_transaction_receipt(r.tx_hash)
#                     if tx_receipt and tx_receipt.status == 1:
#                         # 构造消息签名（例如 "user_id|amount|tx_hash"）
#                         message = f"{r.user_id}|{r.amount}|{r.tx_hash}"
#                         message_hash = Web3.keccak(text=message)
#                         signed = w3.eth.account.sign_message(eth_account.messages.encode_defunct(message_hash), private_key=private_key)
#                         signature = signed.signature.hex()

#                         # 更新数据库
#                         r.status = RedeemStatus.confirmed
#                         r.extra_info = {"signature": signature}
#                         session.add(r)
#                         await session.commit()
#                         logger.info(f"✅ Redeem {r.id} 已确认并签名")
#                         processed_txs.add(r.tx_hash)

#         except Exception as e:
#             logger.error(f"签名轮询异常: {e}")

#         await asyncio.sleep(settings.POLL_INTERVAL_SECONDS)
