# backend/app/blockchain.py
import json
from decimal import Decimal
from web3 import Web3
from web3.exceptions import TransactionNotFound
from .config import settings

# initialize web3
_w3 = Web3(Web3.HTTPProvider(settings.ETH_NODE_URL))

def to_checksum(addr: str) -> str:
    return Web3.to_checksum_address(addr)

class Blockchain:  # 将 BlockchainClient 改为 Blockchain
    def __init__(self):
        self.w3 = _w3
        self.chain_id = int(settings.CHAIN_ID)
        self.token = None
        # load ABI (support both plain ABI json array or full artifact)
        try:
            with open(settings.ABI_PATH, "r", encoding="utf-8") as f:
                j = json.load(f)
                if isinstance(j, dict) and "abi" in j:
                    abi = j["abi"]
                else:
                    abi = j
            if settings.TOKEN_ADDRESS:
                self.token = self.w3.eth.contract(address=to_checksum(settings.TOKEN_ADDRESS), abi=abi)
        except Exception as e:
            print("blockchain init: failed loading ABI/contract:", e)
            self.token = None

        # account from PRIVATE_KEY (may be empty)
        self.account = None
        if settings.PRIVATE_KEY:
            try:
                self.account = self.w3.eth.account.from_key(settings.PRIVATE_KEY)
            except Exception as e:
                print("blockchain init: failed loading account:", e)
                self.account = None

    def to_units(self, amount: Decimal) -> int:
        factor = 10 ** int(settings.TOKEN_DECIMALS)
        return int(Decimal(amount) * factor)

    def mint(self, to_address: str, amount):
        if not self.token or not self.account:
            raise RuntimeError("token contract or account not configured")
        to = to_checksum(to_address)
        amount_units = self.to_units(amount)
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.token.functions.mint(to, amount_units).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 300000,
            "gasPrice": self.w3.to_wei("2", "gwei"),
            "chainId": self.chain_id
        })
        signed = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        return self.w3.to_hex(tx_hash)

    def burn(self, from_address: str, amount):
        if not self.token or not self.account:
            raise RuntimeError("token contract or account not configured")
        frm = to_checksum(from_address)
        amount_units = self.to_units(amount)
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.token.functions.burn(frm, amount_units).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 300000,
            "gasPrice": self.w3.eth.gas_price,
            "chainId": self.chain_id
        })
        signed = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        return self.w3.to_hex(tx_hash)

    def get_receipt(self, tx_hash: str, timeout: int = 120):
        return self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)

# singleton client
client = Blockchain()  # 这里也要相应修改