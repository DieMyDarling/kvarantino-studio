"""Выбор постановки по языку и названию действия из сценария."""

from PIL import Image

from . import (
    ads,
    bear,
    books,
    bus,
    gallery,
    generic,
    interview,
    kitchen,
    parking,
    pool,
    radio,
    rice,
    taxi,
    toys,
)
from .primitives import Canvas
from .registry import GENERIC, KITCHEN, PRESETS, options

__all__ = ["frame", "options", "KITCHEN", "GENERIC", "PRESETS"]
PAINTERS = {
    "pool": pool.draw,
    "taxi": taxi.draw,
    "radio": radio.draw,
    "parking": parking.draw,
    "books": books.draw,
    "bus": bus.draw,
    "interview": interview.draw,
    "rice": rice.draw,
    "toys": toys.draw,
    "ads": ads.draw,
    "gallery": gallery.draw,
    "bear": bear.draw,
    "kitchen": kitchen.draw,
}


def frame(lang: str, i: str, t: float, u: float, label: str) -> Image.Image:
    # У кухни и универсальных действий исторически нет префикса группы.
    if i not in options(lang):
        raise ValueError(f"Unknown scene {i} for {lang}")
    if i in GENERIC:
        p = Canvas(lang, i, t, u)
        generic.draw(p, label)
    else:
        group, cue = ("kitchen", i) if i in KITCHEN else i.split("/", 1)
        p = Canvas(lang, cue, t, u)
        PAINTERS[group](p)
    return p.image
