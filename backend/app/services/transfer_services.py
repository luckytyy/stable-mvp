# app/blockchain/transfer_service.py
from web3 import Web3
from app.config import settings
from ..blockchain_new.web3_utils import get_contract
import logging

logger = logging.getLogger(__name__)

class TransferService:
    def __init__(self):
        self.web3 = Web3(Web3.HTTPProvider(settings.ETH_RPC_URL))
        self.contract = get_contract()
        self.admin_account = self.web3.eth.account.from_key(settings.PRIVATE_KEY)

    def transfer_usdc(self, to_address: str, amount: float):
        """执行链上USDC转账（mint或transfer都可）"""
        try:
            decimals = self.contract.functions.decimals().call()
            scaled_amount = int(amount * (10 ** decimals))

            txn = self.contract.functions.mint(
                Web3.to_checksum_address(to_address),
                scaled_amount
            ).build_transaction({
                'from': self.admin_account.address,
                'nonce': self.web3.eth.get_transaction_count(self.admin_account.address),
                'gas': 200000,
                'gasPrice': self.web3.eth.gas_price,
            })

            signed_txn = self.web3.eth.account.sign_transaction(txn, private_key=settings.PRIVATE_KEY)
            tx_hash = self.web3.eth.send_raw_transaction(signed_txn.raw_transaction)
            logger.info(f"✅ USDC transfer transaction sent: {tx_hash.hex()}")
            return tx_hash.hex()
        except Exception as e:
            logger.error(f"❌ Transfer error: {e}")
            raise
