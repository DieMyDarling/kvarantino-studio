"""Последний автобус."""

from .locales import translations
from .primitives import INK, B, C, Canvas, D, L, M, P, W, Y


# Движение автобуса задаётся одной координатой, чтобы корпус и колёса сдвигались вместе.
def draw(p: Canvas) -> None:
    tr = translations("bus", p.lang)

    def bus(x):
        x = int(x)
        p.rect(x, 30, 85, 37, Y, INK)
        p.rect(x, 54, 85, 6, P)
        for q in range(5):
            p.rect(x + 4 + q * 16, 34, 13, 15, D, INK)
            p.rect(x + 6 + q * 16, 36, 6, 3, C)
        for q in (16, 70):
            p.ellipse(x + q, 67, 7, 7, INK)
            p.ellipse(x + q, 67, 3, 3, W)

    if p.cue in ("stop", "bus", "route", "watch", "door", "sleep", "shop"):
        p.rect(0, 65, 198, 17, B)
        p.ellipse(177, 18, 10, 10, W)
        p.ellipse(181, 14, 9, 9, D)
        if p.cue in ("door", "shop", "sleep"):
            p.rect(6, 23, 99, 48, L, INK)
            p.rect(10, 34, 49, 31, Y, INK)
            p.rect(65, 34, 31, 36, D, INK)
            p.text(55, 27, tr("ПРОДУКТЫ"), INK, 9)
            p.person(143, 44, M, L, "!", -1, False, True)
            p.top(tr("23:10 • ЗАКРЫТО") if p.cue != "shop" else tr("ХЛЕБ В 23:00"))
        elif p.cue == "watch":
            p.clock(45, 46, 26)
            p.person(139, 45, M, L, "!", -1, False, True)
            p.top("23:10")
        else:
            p.person(21 + int(p.h * 13), 44, M, L, "!", 1)
            p.rect(57, 30, 4, 42, W)
            p.rect(46, 22, 27, 17, C, INK)
            p.text(59, 31, tr("А"), W, 12 if p.lang == "ru" else 9)
            if p.cue != "stop":
                bus(89 + int(110 * p.h) if p.cue == "bus" else 201 - int(114 * p.h))
            p.top(tr("23:30 • НОВЫЙ РЕЙС") if p.cue == "route" else tr("ПОСЛЕДНИЙ • 23:00"))
    elif p.cue in ("hall", "group", "shift"):
        p.crowd(5)
        p.top(tr("КОНЕЦ СМЕНЫ") if p.cue == "group" else tr("НУЖЕН АВТОБУС!"))
    elif p.cue == "date":
        p.sign(tr("ТРАДИЦИИ"), tr("3-й ГОД"), Y)
    else:
        p.person(101, 44, C, INK, "!", 1, True, True)
        p.desk()
        p.rect(50, 64, 98, 18, L, INK)
        p.text(99, 72, tr("ДЕПУТАТ"), INK, 10)
        p.line(77, 69, 72, 47, INK, 4)
        p.ellipse(72, 47, 5, 5, B, W)
        p.top(tr("НЕ ОТДАДИМ!") if p.cue == "mic" else tr("ЧАСЫ ПРИЁМА"))
