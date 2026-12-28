"""Радио и слушатели."""

import math

from .locales import translations
from .primitives import INK, B, Canvas, L, M, P, V, W, Y


# Ноты связывают один и тот же трек в списке записей и в сцене со слушателями.
def draw(p: Canvas) -> None:
    tr = translations("radio", p.lang)

    def notes(x, y):
        for j in range(3):
            a = x + 22 * j
            b = y + int(4 * math.sin(6 * p.t + j * 2))
            p.ellipse(a, b, 5, 3, [Y, P, M][j])
            p.rect(a + 4, b - 12, 2, 13, W)
            p.rect(a + 4, b - 13, 6, 3, W)

    if p.cue in ("tracks", "download", "history", "retry"):
        p.person(32, 42, V, INK, "!" if p.cue == "retry" else "", 1, True)
        p.desk()
        p.rect(60, 14, 134, 62, INK)
        for j in range(2):
            b = 31 + j * 25
            p.text(93, b, (tr("МИЛА"), tr("ТРЕК 2"))[j], W, 10, 54)
            p.rect(122, b - 7, 67, 14, B)
            if not j:
                p.rect(124, b - 5, 62, 10, M)
            elif p.cue == "retry":
                p.text(155, b, tr("ЗАНОВО?"), P, 10, 61)
            else:
                p.rect(124, b - 5, 9 + int(7 * p.h), 10, Y)
        p.top(tr("15 ЛЕТ ОПЫТА") if p.cue == "retry" else tr("ДВА ТРЕКА"))
    elif p.cue in ("crowd", "three", "sing", "stage", "loop"):
        for j in range(6):
            p.rect(15 + j * 31, 0, 4, 52, B)
            p.ellipse(16 + j * 31, 21, 4, 4, [Y, P, M][(j + p.flash) % 3])
        if p.cue == "stage":
            p.person(97, 38, P, L, "+", 1, False, True)
            notes(134, 47)
        else:
            notes(72, 32)
        for j in range(
            {"crowd": 2, "three": 3, "sing": 6, "stage": 7, "loop": int(3 + 4 * p.h)}[p.cue]
        ):
            x = (
                99
                + (
                    j
                    - (
                        {
                            "crowd": 2,
                            "three": 3,
                            "sing": 6,
                            "stage": 7,
                            "loop": int(3 + 4 * p.h),
                        }[p.cue]
                        - 1
                    )
                    / 2
                )
                * 27
            )
            y = 62 + int(5 * math.sin(p.t * 6 + j))
            p.ellipse(x, y, 11, 12, INK)
            p.rect(x - 12, y + 10, 24, 19, INK)
            p.line(x + 5, y + 14, x + 15, y - 10, INK, 5)
        p.top(
            {
                "crowd": tr("ПЕРВЫЙ ЭФИР"),
                "three": tr("ЕЩЁ РАЗ!"),
                "sing": tr("ПРИПЕВ ХОРОМ"),
                "stage": tr("МИЛА • ЖИВОЙ ЗВУК"),
                "loop": tr("ЭФИР → СЛУШАТЕЛИ"),
            }[p.cue]
        )
    else:
        p.person(92, 42, V, INK, "+", 1, True, True)
        p.desk()
        notes(13, 44)
        for x in (65, 133):
            p.ellipse(x, 67, 22, 10, INK, W)
            p.ellipse(x + int(7 * math.sin(p.t * 5)), 65, 5, 3, P)
        p.top(tr("ИНТЕРВЬЮ") if p.cue in ("interview", "mic") else tr("ПЯТНИЦА • DJ"))
