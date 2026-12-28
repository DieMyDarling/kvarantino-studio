"""Опыт с белым медведем."""

from .primitives import INK, B, C, Canvas, L, M, P, V, W, Y


# Колокольчик отмечает мысли о белом медведе. По этим сигналам сравниваем группы.
def draw(p: Canvas) -> None:
    def bear(x, y):
        for j in (-15, 15):
            p.ellipse(x + j, y - 13, 7, 7, W, INK)
            p.ellipse(x + j, y - 13, 4, 4, L)
        p.ellipse(x, y, 20, 18, W, INK)
        p.ellipse(x, y + 7, 10, 8, "#f0daba", L)
        for j in (-8, 8):
            p.ellipse(x + j, y - 4, 2, 2, INK)
        p.ellipse(x, y + 3, 4, 3, INK)
        p.line(x, y + 5, x, y + 9, INK)
        p.line(x - 3, y + 9, x + 3, y + 9, INK)

    def bell(x, y):
        p.ellipse(x, y - 4, 17, 13, Y, INK)
        p.rect(x - 20, y, 41, 5, INK)
        p.rect(x - 17, y + 1, 35, 2, L)
        p.rect(x - 2, y - 21, 5, 5, W, INK)
        p.rect(x - 5, y - 24, 11, 5, Y, INK)
        if p.cue == "ding":
            for side in (-1, 1):
                for a in (-1, 0, 1):
                    p.line(
                        x + side * 20,
                        y - 12 + a * 8,
                        x + side * (26 + p.flash * 4),
                        y - 12 + a * 12,
                        W,
                        2,
                    )

    if p.cue in ("forget", "again", "check"):
        p.person(42, 42, V, INK, "!" if p.cue == "check" else "", 1, True, True)
        p.desk()
        p.phone(
            135,
            40,
            [
                "MANTAN",
                "LUPA?" if p.cue == "forget" else "CEK..." if p.cue == "again" else "INGAT!",
            ],
        )
        if p.cue == "check":
            for x in (129, 141):
                p.ellipse(x, 54, 6, 6, P)
            p.poly([(123, 55), (147, 55), (135, 65)], P, None)
    elif p.cue in ("bell", "rule", "ding", "free", "open"):
        p.person(35, 42, V, INK, "!" if p.cue in ("rule", "ding") else "+", 1, True, True)
        p.desk()
        bell(98, 61 + p.bob)
        if p.cue == "bell":
            p.clock(156, 44, 17)
        else:
            bear(156, 43 + p.bob)
        if p.cue == "rule":
            p.line(135, 60, 177, 25, P, 4)
        p.top(
            {
                "bell": "5 MENIT",
                "rule": "JANGAN DIPIKIRIN",
                "ding": "TING!",
                "free": "TERUS?",
                "open": "SEKARANG BOLEH",
            }[p.cue]
        )
    elif p.cue in ("compare", "groups", "more"):
        p.rect(98, 0, 2, 82, INK)
        p.tag(49, 11, "BOLEH", M, 90)
        p.tag(149, 11, "TADI DILARANG", P, 94)
        bear(49, 48)
        if p.cue == "compare":
            p.text(149, 48, "?", Y, 24)
        else:
            bear(149, 44)
            if p.u > 0.2:
                bear(126, 60)
            if p.u > 0.45:
                bear(173, 60)
    elif p.cue in ("bear", "why", "loop"):
        p.person(41, 43, V, INK, "!", 1, True, True)
        p.desk()
        p.ellipse(73, 39, 4, 4, W)
        p.ellipse(88, 30, 6, 6, W)
        p.ellipse(136, 47, 39, 29, W)
        bear(136, 48 + p.bob)
        if p.cue == "why":
            p.text(172, 39, "?", Y, 18)
        p.top("EFEK PANTULAN" if p.cue == "loop" else "BERUANG KUTUB")
    else:
        p.person(41, 43, B, INK, "!" if p.cue == "final" else "", 1, True, True)
        p.rect(24, 20, 35, 10, C, INK)
        p.rect(39, 28, 26, 4, B, INK)
        p.ellipse(43, 25, 3, 3, Y, INK)
        p.rect(72, 43, 13, 40, Y, INK)
        if p.cue in ("end", "none", "final"):
            p.person(169, 42, Y, INK, "+", -1, False, True)
        elif p.cue == "gate":
            p.person(172 - 38 * p.h, 42, P, INK, "+", -1)
        p.rect(76, 60, 121, 8, W, INK)
        for k in range(6):
            p.rect(81 + k * 20, 61, 10, 6, P)
        if p.cue == "final":
            p.ellipse(68, 24, 4, 4, W)
            p.ellipse(81, 16, 6, 6, W)
            bear(113, 23 + p.bob)
        else:
            p.tag(
                119,
                11,
                {
                    "guard": "SATPAM",
                    "gate": "BERUANG?",
                    "end": "ADA YANG MASUK?",
                    "none": "NGGAK, PAK",
                }[p.cue],
            )
