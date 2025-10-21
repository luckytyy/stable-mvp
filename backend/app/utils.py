import json
from pathlib import Path

def load_abi(path: str):
    p = Path(path)
    return json.loads(p.read_text())
