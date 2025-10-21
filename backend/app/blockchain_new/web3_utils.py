# backend/app/blockchain/web3_utils.py
from web3 import Web3
from eth_account import Account
import json
from ..config import settings

# 初始化 Web3 客户端
w3 = Web3(Web3.HTTPProvider(settings.ETH_NODE_URL))
if not w3.is_connected():
    raise RuntimeError(f"❌ 无法连接以太坊节点：{settings.ETH_NODE_URL}")

# 私钥账户
account = Account.from_key(settings.PRIVATE_KEY)
CHAIN_ID = settings.CHAIN_ID

def get_contract(abi_path: str = None, address: str = None):
    """加载合约 ABI 并返回实例"""
    abi_file = abi_path or settings.ABI_PATH
    with open(abi_file, "r") as f:
        abi = json.load(f)
    addr = Web3.to_checksum_address(address or settings.TOKEN_ADDRESS)
    return w3.eth.contract(address=addr, abi=abi)

def build_and_send_tx(fn, from_address=None, private_key=None, value=0):
    """
    通用函数：签名并发送交易
    fn: 合约函数调用（fn = contract.functions.xxx(...)）
    """
    sender = from_address or account.address
    key = private_key or settings.PRIVATE_KEY
    nonce = w3.eth.get_transaction_count(sender)
    tx = fn.build_transaction({
        "chainId": CHAIN_ID,
        "from": sender,
        "nonce": nonce,
        "gas": 300000,
        "gasPrice": w3.eth.gas_price,
        "value": value
    })
    signed = w3.eth.account.sign_transaction(tx, key)
    txh = w3.eth.send_raw_transaction(signed.rawTransaction)
    return txh.hex()

def get_receipt(tx_hash: str):
    """等待并返回交易回执"""
    try:
        return w3.eth.wait_for_transaction_receipt(tx_hash, timeout=30)
    except Exception:
        return None
