import json
from pathlib import Path


def load_lot_size(ticker):
    path = Path(__file__).resolve().parent.parent / f"{ticker}.json"
    return json.loads(path.read_text(encoding="utf-8"))[0]["LOTSIZE"]

def load_min_step(ticker):
    path = Path(__file__).resolve().parent.parent / f"{ticker}.json"
    return json.loads(path.read_text(encoding="utf-8"))[0]["MINSTEP"]
