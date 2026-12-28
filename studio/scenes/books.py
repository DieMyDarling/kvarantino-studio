"""Книжный клуб."""

import math

from .locales import translations
from .primitives import INK, B, Canvas, L, M, P, V, W, Y


# Книга и закладка должны оставаться узнаваемыми при смене плана.
def draw(p: Canvas) -> None:
    tr = translations("books", p.lang)

    def book(x, y):
        p.rect(x - 20, y - 12, 41, 28, P, INK)
        p.rect(x - 18, y - 15, 36, 28, W, INK)
        p.rect(x - 1, y - 13, 2, 26, L)
        for k in range(4):
            for u0 in (-15, 4):
                p.rect(x + u0, y - 10 + 5 * k, 11, 2, B)
        p.rect(x + 9, y - 18, 5, 13, Y)

    if p.cue in ("throw", "missing", "pocket", "book"):
        p.person(41, 40, M, L, "!", 1, False, True)
        p.desk()
        if p.cue == "throw":
            p.rect(174, 0, 24, 65, B)
            book(80 + int(73 * p.h), 54 - int(22 * math.sin(p.h * 3.14)))
        elif p.cue == "missing":
            p.rect(82, 22, 43, 44, L, INK)
            p.rect(88, 25, 32, 40, INK)
            p.text(104, 46, "?", Y, 22)
            book(156, 56)
        else:
            book(132, 48)
            p.rect(139, 22 + int(p.h * 24), 7, 24, Y, INK)
        p.top(
            {
                "throw": tr("КОНЕЦ"),
                "missing": tr("А БРАТ ГДЕ?"),
                "book": tr("КНИЖНЫЙ КЛУБ"),
                "pocket": tr("ЗАКЛАДКА"),
            }[p.cue]
        )
    elif p.cue in ("tea", "cup", "whisper", "group"):
        if p.cue == "group":
            p.crowd(4)
        else:
            p.person(41, 43, M, L, "", 1)
            p.person(
                151 - int(34 * p.h) if p.cue == "whisper" else 151,
                43,
                V,
                INK,
                "!",
                -1,
                True,
            )
            p.desk()
            p.rect(78, 46, 32, 23, W, INK)
            p.ellipse(93, 46, 16, 4, L, INK)
            for x in (86, 95, 103):
                p.line(x, 40, x + 3, 31 + p.bob, W, 2)
        p.top(
            tr("ВКУСНЫЙ ЧАЙ")
            if p.cue == "cup"
            else tr("А БРАТ ГДЕ?")
            if p.cue == "whisper"
            else tr("У ЧАЙНИКА")
        )
    else:
        p.crowd(3)
        book(53, 68)
        p.line(129, 77, 118, 49, INK, 4)
        p.ellipse(118, 48, 6, 6, B, W)
        p.top(
            tr("АПЛОДИСМЕНТЫ")
            if p.cue == "clap"
            else tr("ЕСТЬ ВОПРОСЫ?")
            if p.cue == "mic"
            else tr("ВСТРЕЧА С АВТОРОМ")
        )
