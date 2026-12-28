"""Пост из отпуска."""

import math

from .locales import translations
from .primitives import INK, Canvas, D, G, L, M, P, V, W, Y


# У бассейна границы фотографии решают, что из происходящего увидит зритель в ленте.
def draw(p: Canvas) -> None:
    tr = translations("pool", p.lang)
    if p.cue in ("shift", "pay"):
        p.person(57, 44, P, L, "", 1, False, True)
        p.desk()
        p.laptop(96, 69)
        if p.cue == "pay":
            p.cash(160, 54 - int(p.h * 17))
            p.text(158, 64, "− 1/3", P, 13)
        else:
            p.clock(149, 42, 22)
        p.top(tr("ПЕРВЫЙ ПЛАТЁЖ") if p.cue == "pay" else tr("ЕЩЁ ОДНА СМЕНА"))
    elif p.cue == "clock":
        p.person(48, 43, V, INK, "!", 1)
        p.clock(136, 45, 28)
        p.top("07:00" if p.u < 0.65 else tr("УЖЕ ПОРА"))
    else:
        p.rect(0, 0, 198, 82, "#6497d5")
        p.ellipse(170, 26, 14, 14, Y)
        if p.cue in ("hotel", "post", "feed", "sun"):
            p.rect(3, 16, 71, 48, L, INK)
            for x in range(9, 70, 15):
                for y in (22, 35, 48):
                    p.rect(x, y, 10, 9, D, INK)
                    p.rect(x, y, 7, 2, W)
            p.text(38, 14, "★★★★★", Y, 11)
        p.rect(0, 53, 198, 10, W)
        if p.cue in ("bucket", "clean"):
            bx = 39 if p.cue == "bucket" else 21 + int(50 * p.h)
            if p.cue == "clean":
                p.person(bx + 8, 35, G, INK, "", 1, True)
            p.rect(bx - 10, 46, 19, 16, Y, INK)
            p.rect(bx - 12, 44, 23, 5, L, INK)
        p.person(
            112,
            32 + int(27 * p.h) if p.cue in ("bucket", "clean", "pool") else 45,
            P,
            L,
            "+",
            -1,
            False,
            True,
        )
        p.rect(0, 62, 198, 22, "#1f90ba")
        for x in range(-8, 198, 21):
            p.rect(x + int(p.t * 14) % 21, 69 + int(4 * math.sin(x + p.t)), 14, 2, M)
        if p.cue in ("phone", "crop", "post", "feed"):
            for x in (12, 182):
                for y in (21, 73):
                    p.line(x, y, x + (-10 if x > 50 else 10), y, W, 2)
                    p.line(x, y, x, y + (8 if y < 44 else -8), W, 2)
            if p.flash:
                p.ellipse(172, 29, 4, 4, P)
        p.top(
            {
                "bucket": tr("ДУБЛЬ 1"),
                "clean": tr("ДУБЛЬ 2"),
                "phone": tr("● ЗАПИСЬ"),
                "post": tr("ВРЕМЯ ДЛЯ СЕБЯ"),
                "crop": tr("А ГДЕ ОТЕЛЬ?"),
                "hotel": tr("1 НОЧЬ • 3 ПЛАТЕЖА"),
                "feed": "00:08",
                "pool": tr("ВОСКРЕСЕНЬЕ"),
                "sun": tr("БАССЕЙН"),
            }[p.cue]
        )
