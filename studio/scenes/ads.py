"""Производство баннеров."""

from .primitives import INK, B, C, Canvas, D, G, L, M, P, V, W, Y


# При переходе от шести вариантов к шестидесяти меняем плотность сетки баннеров.
def draw(p: Canvas) -> None:
    def banner(x, y, k):
        p.rect(x - 24, y - 15, 49, 30, [C, V, B, M][k], INK)
        if k == 1:
            p.ellipse(x + 13, y - 7, 5, 5, W)
            p.ellipse(x + 10, y - 9, 4, 4, V)
        else:
            p.ellipse(x + 13, y - 7, 5, 5, Y)
        p.poly(
            [
                (x - 22, y + 12),
                (x - 7, y - 8),
                (x + 3, y + 2),
                (x + 8, y - 3),
                (x + 22, y + 12),
            ],
            G,
        )
        if k == 2:
            for z in range(11):
                xx = x - 20 + z * 4
                yy = y - 14 + (z * 13 + int(p.t * 30)) % 25
                p.line(xx, yy, xx - 2, yy + 3, C)

    def lida(smile=False):
        p.person(37, 43, P, "#7d3133", "+" if smile else "!", 1, True)
        p.desk()
        p.laptop(41, 65)

    if p.cue in ("leave", "one", "clock", "secret", "ten", "burn"):
        lida(p.cue in ("one", "clock"))
        p.clock(99, 43, 16)
        if p.cue == "one":
            p.robot(155, 39, M)
        elif p.cue == "burn":
            for x in [68, 109, 150]:
                p.poly(
                    [
                        (x, 80),
                        (x + 4, 59 + p.bob),
                        (x + 8, 66),
                        (x + 14, 51 - p.bob),
                        (x + 24, 80),
                    ],
                    P,
                )
                p.ellipse(x + 11, 75, 6, 6, Y)
        else:
            p.person(164, 40, Y, INK, "+" if p.cue == "ten" else "", -1, False, True)
        p.top(
            {
                "leave": "LEMBUR LAGI?",
                "one": "SISA 5 JAM",
                "clock": "11.00 · SELESAI",
                "secret": "JUJUR?",
                "ten": "IDE BOS",
                "burn": "LIDA",
            }[p.cue]
        )
    elif p.cue in ("city", "sun", "rain", "dry"):
        if p.cue in ("city", "sun"):
            for z in range(3):
                x = 37 + 62 * z
                banner(x, 41, z if p.cue == "sun" else 0)
                p.tag(
                    x,
                    67,
                    (
                        ["JAKARTA", "SOLO", "BALI"]
                        if p.cue == "city"
                        else ["PAGI", "MALAM", "HUJAN"]
                    )[z],
                    Y,
                    58,
                    9,
                )
            p.top("VERSI BARU")
        else:
            banner(52, 42, 2)
            p.line(81, 42, 114, 42, W, 3)
            p.poly([(116, 42), (106, 35), (106, 49)], W)
            banner(145, 42, 3 if p.cue == "dry" and p.h > 0.5 else 2)
            p.top("TANPA HUJAN?" if p.cue == "dry" else "HUJAN")
    elif p.cue in ("six", "sixty", "pick", "choose", "two", "oneout"):
        if p.cue == "six":
            lida(True)
        else:
            p.robot(29, 42, M)
        if p.cue in ("two", "oneout"):
            p.robot(170, 42, V)
        if p.cue == "oneout":
            banner(98, 47, 0)
            p.top("1 PILIHAN")
        else:
            n = 6 if p.cue == "six" else (6 + int(54 * p.h) if p.cue == "sixty" else 60)
            for j in range(n):
                x = 58 + j % 10 * 10
                y = 24 + j // 10 * 9
                p.rect(x, y, 10, 8, [C, M, P, V][j % 4], INK)
                p.rect(x + 2, y + 4, 6, 2, Y)
            if p.cue == "choose":
                p.rect(56 + int(9 * p.u) * 10, 31, 14, 12, None, Y)
            p.top(
                {
                    "six": "6 × 10 MENIT",
                    "sixty": str(n) + " BANNER",
                    "pick": "DIPAKAI SEMUA?",
                    "choose": "PILIH SATU",
                    "two": "AI 1 + AI 2",
                }[p.cue]
            )
    elif p.cue == "hours":
        p.sign("60 × 10 MENIT", "10 JAM", P)
        p.tag(127, 12, "+4 JAM", Y)
    elif p.cue == "coal":
        for j in range(2):
            x = 49 + j * 98
            p.rect(x - 39, 51, 76, 22, L, INK)
            for k in range(3 + j * 2):
                p.rect(x - 35 + k * 14, 34, 9, 18, B, INK)
                p.ellipse(x - 30 + k * 14, 28 + p.bob, 5, 5, W)
            for k in range(4 + int(9 * p.h) * j):
                p.ellipse(x - 32 + k % 7 * 10, 67 - k // 7 * 8, 5, 5, INK, D)
        p.top("PARADOKS JEVONS")
