"""Универсальные сценки с подписью из сценария."""

from .primitives import INK, C, Canvas, M, V, Y


def draw(p: Canvas, label: str) -> None:
    i = p.cue
    if i == "office":
        p.person(45, 43, C, INK, "!", 1, True, True)
        p.desk()
        p.laptop(69, 65)
        p.stack(140, 65, 2 + int(p.h * 6))
        p.top(label)
    elif i == "crowd":
        p.crowd(2 + int(p.h * 3))
        p.top(label)
    elif i == "time":
        p.clock(45, 45, 23)
        p.person(142, 43, V, INK, "!", -1, True)
        p.desk(73)
        p.top(label)
    elif i == "robot":
        p.person(45, 43, C, INK, "!", 1, True, True)
        p.robot(133, 41, M)
        p.desk()
        p.top(label)
    elif i == "traffic":
        p.rect(0, 59, 198, 23, INK)
        p.car(12 + int(p.u * 158), 58, Y, True)
        p.top(label)
    elif i == "paper":
        p.person(50, 42, M, INK, "!", 1, True)
        p.desk()
        p.page(110, 25, 52, 40)
        p.top(label)
    elif i == "news":
        p.sign(label, "?!" if p.h > 0.55 else "...")
    else:
        raise ValueError("Unknown scene " + i)
