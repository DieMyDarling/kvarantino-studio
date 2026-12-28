"""Завтрак по рецепту."""

import math

from .locales import translations
from .primitives import INK, B, C, Canvas, L, M, P, W, Y


# На кухне фиксируем положение сковороды, чтобы было видно, что меняется при готовке.
def draw(p: Canvas) -> None:
    tr = translations("kitchen", p.lang)

    def pan(x, y):
        p.rect(x + 20, y - 5, 40, 8, INK)
        p.ellipse(x, y, 30, 14, INK, W)
        p.ellipse(x, y - 1, 25, 10, B, INK)
        if p.cue == "scratch":
            p.line(x - 11, y + 4, x + 9, y - 7, W, 2)
        if p.cue == "burn":
            p.ellipse(x, y, 14, 8, L, INK)
            p.ellipse(x, y, 11, 6, INK)

    if p.cue in ("bowl", "spoon"):
        p.person(37, 42, C, INK, "!", 1, True)
        p.desk()
        p.ellipse(124, 58, 33, 16, M, INK)
        p.ellipse(124, 51, 33, 10, W, INK)
        p.ellipse(139, 51, 7, 6, Y)
        x = 100 + int(38 * p.h)
        p.line(x, 37, x + 37, 22, W, 4)
        p.ellipse(x, 36, 9, 4, W, INK)
        p.top(tr("МУКА • 1 ИЛИ 2?") if p.cue == "spoon" else tr("ТВОРОГ + ЯЙЦО"))
    elif p.cue in ("scratch", "pan", "save", "burn"):
        p.person(36, 41, C, INK, "!", 1, True, True)
        p.desk()
        pan(115, 55 + p.bob)
        p.top(
            {
                "scratch": tr("НА ВЫБРОС?"),
                "burn": tr("ВСЁ ПРИЛИПЛО"),
                "pan": tr("СКОВОРОДКА"),
                "save": tr("КАК СПАСТИ"),
            }[p.cue]
        )
    elif p.cue == "pizza":
        p.person(45, 42, P, INK, "+", 1, True)
        p.desk()
        p.rect(90, 26, 92, 50, L, INK)
        p.ellipse(136, 51, 36, 22, Y, INK)
        for k in range(7):
            p.ellipse(
                136 + int(23 * math.sin(k * 1.8)),
                51 + int(14 * math.sin(k * 3.7)),
                4,
                4,
                P,
                INK,
            )
        p.top(tr("ЗАВТРАК ДОСТАВЛЕН"))
    elif p.cue == "clock":
        p.clock(50, 45, 26)
        p.text(139, 49, tr("ВРЕМЯ"), Y, 16)
    else:
        p.person(41, 44, C, INK, "!", 1, True, True)
        p.desk()
        words = {
            "phone": [tr("ОДНА"), tr("МИНУТА")],
            "doctor": [tr("2 ТАЙНЫ"), tr("ВРАЧЕЙ")],
            "recipe": [tr("СЫРНИКИ"), tr("ЗА 1 МИН")],
            "scroll": [tr("ЧИТАЙ"), tr("НИЖЕ"), "↓"],
            "feed": [tr("ЕЩЁ"), tr("ОДИН"), tr("РОЛИК")],
        }[p.cue]
        p.phone(133, 46, words)
        p.rect(107, 64, int(1 + p.h * 50), 3, P)
