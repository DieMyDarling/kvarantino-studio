"""Гостевая парковка."""

from .locales import translations
from .primitives import INK, C, Canvas, D, M, P, V, W, Y


# После обсуждения в чате показываем, что происходит с самим парковочным местом.
def draw(p: Canvas) -> None:
    tr = translations("parking", p.lang)
    if p.cue in ("chat", "key", "price"):
        if p.cue == "price":
            p.sign(tr("СТОЯНКА"), tr("300 ₽ В СУТКИ"), Y)
        elif p.cue == "key":
            p.person(52, 43, V, INK, "!", 1, True, True)
            p.desk()
            p.ellipse(112, 41 + p.bob, 10, 10, Y, INK)
            p.ellipse(112, 41 + p.bob, 5, 5, D)
            p.rect(120, 38 + p.bob, 48, 6, Y)
            p.rect(145, 42 + p.bob, 6, 10, Y)
            p.rect(159, 42 + p.bob, 7, 10, Y)
            p.top(tr("КЛЮЧИ"))
        else:
            p.person(43, 41, C, INK, "!", 1, True, True)
            p.desk()
            p.phone(131, 48, [tr("ЧАТ ДОМА"), tr("ЧЬЯ"), tr("МАШИНА?")])
    else:
        p.rect(0, 46, 198, 36, "#555678")
        for x in [1, 66, 131, 196]:
            p.rect(x, 46, 2, 36, W)
        for k in range(3):
            if p.cue == "paid" or k == 1 and p.cue in ("guest", "wait"):
                continue
            x = 34 + 65 * k
            if k == 1 and p.cue == "last":
                x -= int(176 * (1 - p.h))
            p.car(x, 62, [M, P if p.cue != "swap" else Y, V][k])
        if p.cue in ("guest", "wait"):
            p.car(99, 65, Y)
        p.top(
            {
                "paid": tr("ПЛАТНАЯ • 300 ₽"),
                "last": tr("ПОСЛЕДНЕЕ МЕСТО"),
                "guest": tr("БРАТ ПРИЕХАЛ"),
                "full": tr("СВОБОДНО 0"),
                "wait": tr("СТОЙ!"),
                "swap": tr("МЕСТО ДЛЯ ГОСТЯ"),
            }[p.cue]
        )
