from eth_account.messages import encode_defunct
from web3 import Web3

w3 = Web3()

def verify_signed_message(payload_text: str, signature: str, expected_address: str) -> bool:
    """
    payload_text : 原始明文字符串，签名者对该明文签名
    signature : 0x...
    expected_address : 签名者应为此地址
    """
    try:
        message = encode_defunct(text=payload_text)
        recovered = w3.eth.account.recover_message(message, signature=signature)
        return recovered.lower() == expected_address.lower()
    except Exception:
        return False
