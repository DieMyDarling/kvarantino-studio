"""Ажиотажный спрос."""

import math

from .primitives import INK, C, Canvas, D, G, L, M, P, V, W


# Количество пачек в тележке и на полке показывает, как возникает дефицит.
def draw(p: Canvas) -> None:
    def rice(x, y):
        p.poly(
            [
                (x - 9, y),
                (x - 8, y - 14),
                (x - 5, y - 18),
                (x - 8, y - 22),
                (x + 8, y - 22),
                (x + 5, y - 18),
                (x + 9, y - 14),
                (x + 10, y),
            ],
            W,
        )
        p.rect(x - 8, y - 20, 16, 3, G)
        p.rect(x - 7, y - 13, 15, 9, P)
        p.ellipse(x, y - 9, 3, 3, W)

    def rack(num):
        p.rect(75, 22, 116, 55, L, INK)
        p.rect(78, 24, 110, 50, INK)
        for row in (0, 1):
            p.rect(78, 46 + 27 * row, 110, 4, L)
            for k in range(5):
                if k + row * 5 < num:
                    rice(89 + k * 22, 46 + row * 27)

    if p.cue in ("cart", "neighbor", "four", "look", "six", "wife"):
        who = p.cue in ("neighbor", "four", "look")
        p.person(
            37,
            45,
            G if who else V,
            L if who else INK,
            "!" if not who else "",
            1,
            who,
            True,
        )
        x = 128 - int(12 * p.h)
        for side in (-33, 33):
            p.ellipse(x + side, 75, 5, 5, INK)
            p.ellipse(x + side, 75, 2, 2, W)
        p.line(x - 40, 46, x - 52, 33, W, 3)
        p.line(x - 52, 33, x - 65, 33, W, 3)
        n = 4 if who else 6
        for k in range(n):
            rice(
                x - 29 + 21 * (k % 4),
                62 - (k // 4) * 20 - (int((1 - p.h) * 25) if k == n - 1 else 0),
            )
        for k in range(9):
            p.rect(x - 41 + k * 10, 47, 2, 19, C)
        for y in (46, 57, 66):
            p.rect(x - 42, y, 85, 2, C)
        p.top("PAK DARTO · 4" if who else "6 KANTONG?!" if p.cue == "wife" else "6 KANTONG")
    elif p.cue in ("chat", "one", "reply", "thanks", "proof", "photo"):
        p.person(41, 44, V, INK, "+" if p.cue in ("thanks", "photo") else "!", 1, True, True)
        p.phone(
            131,
            43,
            {
                "chat": ["BERAS", "HABIS!"],
                "one": ["BELI", "SATU", "YA"],
                "reply": ["GRUP RT", "..."],
                "thanks": ["TERIMA", "KASIH!"],
                "proof": ["BUKTI?"],
                "photo": ["UNTUNG", "DAPAT!"],
            }[p.cue],
        )
        p.tag(42, 10, "GRUP RT", M, 78)
    elif p.cue == "salt":
        p.person(36, 45, G, L, "+", 1, True)
        p.desk()
        p.rect(134, 31, 42, 39, W, INK)
        p.rect(132, 26, 46, 7, C, INK)
        p.text(155, 50, "GARAM", D, 8, 39)
        p.line(55, 53, 103, 47 + p.bob, L, 4)
        p.ellipse(104, 47 + p.bob, 10, 4, W, INK)
        p.top("SATU SENDOK TEH")
    elif p.cue == "line":
        p.crowd(4)
        p.top("MASIH ADA?")
    else:
        rack(10 if p.cue == "full" else max(0, 10 - int(p.u * 13)) if p.cue == "loop" else 0)
        p.person(33, 46, C, INK, "!" if p.cue != "wipe" else "", 1, False, True)
        if p.cue == "wipe":
            p.rect(73 + int(35 * (math.sin(p.t * 6) + 1)), 39, 28, 10, M, INK)
        p.top(
            {
                "empty": "12.00 · HABIS",
                "wipe": "CUMA DILAP",
                "full": "PENUH LAGI",
                "last": "BERAS HABIS?",
                "loop": "TEOREMA THOMAS",
            }[p.cue]
        )
