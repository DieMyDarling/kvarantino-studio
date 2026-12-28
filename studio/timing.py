"""Единицы времени студии. Эти же настройки читает рендерер Node.js."""

from math import floor

from .common import ROOT, load

CFG = load(ROOT / "format.json")
FPS = CFG["logicalFps"]
OUTPUT_FPS = CFG["output"]["fps"]
REPEAT, remainder = divmod(OUTPUT_FPS, FPS)
if remainder or not REPEAT:
    raise ValueError("Output fps must be a multiple of logical fps")
COVER_FRAMES = round(CFG["coverSeconds"] * OUTPUT_FPS)


def tick_at(seconds: float) -> int:
    # В точке между кадрами JS Math.round выбирает следующий кадр.
    return floor(seconds * FPS + 0.5)
