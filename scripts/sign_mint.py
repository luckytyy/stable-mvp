#!/usr/bin/env python3
# sign_mint.py
import sys, time
from eth_account import Account
from eth_account.messages import encode_defunct

# Usage:
# python3 sign_mint.py <admin_privkey> <admin_address> <to_address> <amount> [timestamp]
# Example:
# python3 sign_mint.py 0xac09... 0xf39F... 0x90F7... 100

if len(sys.argv) < 5:
    print("Usage: sign_mint.py <admin_privkey> <admin_address> <to_address> <amount> [timestamp]")
    sys.exit(1)

priv = sys.argv[1]
admin_addr = sys.argv[2]
to_addr = sys.argv[3]
amount = sys.argv[4]
timestamp = sys.argv[5] if len(sys.argv) > 5 else str(int(time.time()))

message = f"{admin_addr}|{to_addr}|{amount}|{timestamp}"
msg = encode_defunct(text=message)
acct = Account.from_key(priv)
signed = acct.sign_message(msg)

print("message:", message)
print("signature:", signed.signature.hex())
print("timestamp:", timestamp)
