"""Дорога на работу."""

import math

from .locales import translations
from .primitives import INK, B, C, Canvas, D, G, L, M, P, V, W, Y


# В эпизоде с такси оставляем оба варианта пути в одном кадре для сравнения времени.
def draw(p: Canvas) -> None:
    tr = translations("taxi", p.lang)
    if p.cue in ("old", "train", "cow"):
        p.rect(0, 49, 198, 33, G)
        if p.cue == "cow":
            for x in (100, 118, 143, 152):
                p.rect(x, 55, 4, 16, INK)
            p.ellipse(125, 48, 35, 16, W, INK)
            p.ellipse(119, 48, 11, 9, INK)
            p.ellipse(145, 41, 7, 6, INK)
            p.ellipse(88, 42 + p.bob, 15, 14, W, INK)
            p.ellipse(86, 48 + p.bob, 12, 6, P, INK)
            for x in (82, 94):
                p.ellipse(x, 38 + p.bob, 2, 2, INK)
                p.line(x, 30 + p.bob, x + (-5 if x == 82 else 5), 24 + p.bob, Y, 3)
            p.person(30, 46, C, INK, "!", 1, True)
            p.top(tr("КОНЕЧНАЯ?"))
        else:
            p.rect(0, 69, 198, 6, INK)
            for x in range(-170, 210, 84):
                a = x + round(80 * p.h)
                p.rect(a, 28, 82, 38, W, INK)
                p.rect(a, 55, 82, 5, P)
                for k in range(4):
                    p.rect(a + 6 + k * 18, 34, 13, 13, B, INK)
                for k in (12, 65):
                    p.ellipse(a + k, 66, 5, 5, INK)
            p.top(tr("2 ЧАСА В ДОРОГЕ"))
    elif p.cue == "lift":
        p.person(40, 45, V, INK, "!", 1, True)
        p.rect(80, 21, 98, 60, INK)
        q = int(16 * abs(math.sin(5 * p.t)))
        for x in (83 - q, 130 + q):
            p.rect(x, 25, 45, 54, "#9da6c9", B)
        p.top(tr("ЭТАЖ ") + str(9 - int(8 * p.u)))
    elif p.cue in ("compare", "timer", "late", "calendar"):
        p.sign(
            tr("БЫЛО 2 ЧАСА") if p.cue == "compare" else tr("НОРМА 9 МИН"),
            tr("11 МИНУТ!") if p.cue != "calendar" else tr("3 МЕСЯЦА"),
            P,
        )
    elif p.cue == "coffee":
        p.person(55, 44, M, INK, "+", 1, True, True)
        p.desk()
        p.rect(93, 46, 29, 23, W, INK)
        p.rect(89, 42, 37, 5, Y, INK)
        for x in range(97, 118, 7):
            p.line(x, 39, x + 3, 30 + p.bob, W, 2)
        p.clock(160, 44, 21)
        p.top(tr("9 МИНУТ"))
    else:
        p.rect(0, 51, 198, 33, B)
        for x in range(0, 198, 26):
            p.rect(x, 66, 14, 3, W)
        for x in (6, 154):
            p.rect(x, 21, 38, 38, L, INK)
            p.rect(x + 11, 38, 16, 21, D)
            p.text(x + 19, 30, tr("ДОМ") if x < 40 else tr("ОФИС"), INK, 8, 35)
        if p.cue in ("taxi", "eta"):
            p.car(73 + 42 * p.h, 67, Y, True)
        else:
            p.rect(96, 22, 5, 47, INK)
            p.rect(89, 22, 19, 27, INK)
            p.ellipse(98, 30, 5, 5, P)
            p.ellipse(98, 42, 5, 5, G if p.cue == "street" and p.h > 0.8 else B)
        p.top(tr("ПОДАЧА • 2 МИН") if p.cue == "eta" else tr("ЧЕРЕЗ ДОРОГУ"))
