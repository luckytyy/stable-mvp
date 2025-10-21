import os
from web3 import Web3

ABI_PATH = "app/contracts/USDCMock.json"
TOKEN_ADDRESS = os.getenv("TOKEN_ADDRESS")
ETH_NODE_URL = os.getenv("ETH_NODE_URL")

def get_web3():
    return Web3(Web3.HTTPProvider(ETH_NODE_URL))

def get_token_contract(web3: Web3):
    import json
    with open(ABI_PATH) as f:
        abi = json.load(f)["abi"]
    return web3.eth.contract(address=Web3.to_checksum_address(TOKEN_ADDRESS), abi=abi)
