import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_text(path):
    return Path(path).read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read_text(path))


def save(path, value):
    Path(path).write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
