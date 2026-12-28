"""Собеседование."""

from .primitives import INK, B, C, Canvas, D, G, L, M, P, V, W, Y


# На собеседовании различаем кандидатов по одежде даже в кадрах без подписей.
def draw(p: Canvas) -> None:
    def guy(x, suit=True, smile=False):
        p.person(x, 43, C if suit else P, INK, "+" if smile else "", 1, False, smile)
        if suit:
            p.poly([(x - 9, 55), (x + 9, 55), (x, 76)], W)
            p.poly([(x, 57), (x + 3, 61), (x + 2, 69), (x - 2, 69), (x - 3, 61)], P)
        else:
            for y in (63, 70):
                p.rect(x - 16, y, 34, 3, Y)

    if p.cue in ("late", "both", "halo"):
        for k in range(2):
            x = 43 + k * 112
            guy(x, k == 0, k == 0)
            p.tag(
                x,
                11,
                ["+5 MENIT", "+5 MENIT"][k]
                if p.cue == "late"
                else (["TELITI", "RAGU-RAGU"][k] if p.cue == "both" else ["+1", "−1"][k]),
                M if k == 0 else P,
                82,
            )
        p.clock(99, 43, 16)
        if p.cue == "halo":
            p.draw.ellipse((22, 18 + p.bob, 65, 26 + p.bob), outline=Y, width=3)
    elif p.cue in ("minus", "score", "five", "test"):
        p.person(40, 45, V, L, "!" if p.cue == "minus" else "", 1, True, True)
        p.desk()
        p.rect(82, 7, 105, 69, W, INK)
        p.rect(85, 10, 99, 14, B)
        p.text(135, 16, "PENILAIAN", Y)
        if p.cue == "five":
            for k in range(5):
                p.rect(91, 28 + 9 * k, 58, 3, C if k != 4 else L)
                if k < round(4 * min(p.u * 1.5, 1)):
                    p.text(169, 29 + k * 9, "✓", G, 11)
            p.tag(41, 11, "BARU BACA", Y, 79)
        else:
            for k in range(2):
                p.rect(88, 27 + k * 21, 92, 19, D)
                p.text(117, 36 + k * 21, ["JAS", "SWETER"][k], W, 10, 55)
                if p.cue != "test" and (not k or p.h > 0.4):
                    p.text(164, 36 + k * 21, ["0", "−1"][k], [M, P][k], 13)
    elif p.cue in ("monday", "pass", "lateagain", "face", "reveal"):
        guy(52, False, p.cue == "monday")
        p.desk(74)
        if p.cue != "reveal":
            x = 144 - int(121 * p.h) if p.cue == "pass" else 152
            p.person(x, 42, V, L, "!", -1, True, True)
        else:
            p.rect(112, 20, 76, 53, INK)
            p.rect(116, 24, 68, 45, B)
            p.text(150, 45, "SWETER", Y, 12, 66)
        p.top(
            {
                "monday": "08.50 · SENIN",
                "pass": "LEWAT BEGITU AJA",
                "lateagain": "TELAT LAGI?",
                "face": "SIAPA, YA?",
                "reveal": "ORANG YANG SAMA",
            }[p.cue]
        )
    else:
        suit = p.cue not in ("other", "sweater")
        guy(
            35 + round(21 * p.h) if p.cue in ("suit", "sweater") else 44,
            suit,
            suit and p.cue not in ("think", "why"),
        )
        p.person(154, 42, V, L, "+" if suit else "!", -1, True, suit)
        p.desk(73)
        if p.cue in ("think", "other", "why"):
            p.clock(99, 46, 18)
        else:
            p.page(84, 44)
        p.top(
            {
                "suit": "SALAH GEDUNG",
                "sweater": "SALAH GEDUNG",
                "sorry": "MAAF YA, MAS",
                "boss": "SUSAH DICARI",
                "why": "KOK BISA?",
                "think": "1 MENIT",
                "other": "1 MENIT",
                "hired": "DITERIMA",
            }[p.cue]
        )
