"""Геометрия, палитра и общие предметы для миниатюр на студийном экране."""

import functools
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

v = Path(__file__).resolve().parents[2]
# Общая палитра миниатюр. Цвета задаются до увеличения кадра на студийном экране.
INK = "#130e29"
W = "#fff4d7"
Y = "#ffcc53"
P = "#f06584"
M = "#87edd6"
C = "#57b9f1"
B = "#394176"
D = "#253159"
V = "#b287f2"
G = "#a6ce67"
L = "#dca074"


# Размеры шрифта часто повторяются при подгонке текста. Загружаем каждый один раз.
@functools.lru_cache(None)
def ft(z):
    return ImageFont.truetype(str(v / "assets/DejaVuSans-Bold.ttf"), z)


class Canvas:
    """Состояние одного кадра. Время t общее, доля u отсчитывается от начала сцены."""

    def __init__(self, lang: str, cue: str, t: float, u: float):
        self.lang, self.cue, self.t, self.u = lang, cue, t, u
        self.image = Image.new("RGB", (198, 82), D)
        self.draw = ImageDraw.Draw(self.image)
        self.bob = round(1.25 * math.sin(t * 4))
        # Движение заканчивается к середине сцены. Оставляем время рассмотреть результат.
        h = min(1, u * 2.2)
        self.h = h * h * (3 - 2 * h)
        self.flash = int(t * 2.7) % 2
        self.city()

    # Pillow включает правую и нижнюю границы прямоугольника в заливку.
    def rect(self, x, y, w, height, c, edge=None):
        self.draw.rectangle((int(x), int(y), int(x + w - 1), int(y + height - 1)), c, edge)

    def ellipse(self, x, y, a, b, c, edge=None):
        self.draw.ellipse((int(x - a), int(y - b), int(x + a), int(y + b)), c, edge)

    def line(self, x, y, a, b, c, w=1):
        self.draw.line((x, y, a, b), c, w)

    def poly(self, points, c, edge=INK):
        self.draw.polygon(points, c, edge)

    # Уменьшаем кегль по фактической ширине надписи. Перевод может быть длиннее оригинала.
    def text(self, x, y, s, c=W, z=10, w=190):
        while z > 6 and ft(z).getlength(s) > w:
            z -= 1
        self.draw.text(
            (x, y),
            s,
            c,
            font=ft(z),
            anchor="mm",
            stroke_width=1 if z >= 10 else 0,
            stroke_fill=INK,
        )

    def tag(self, x, y, s, c=Y, w=150, z=10):
        a = min(w, int(ft(z).getlength(s) + 12))
        self.rect(x - a // 2, y - 8, a, 17, INK)
        self.rect(x - a // 2, y - 8, 2, 17, c)
        self.text(x, y - 1, s, c, z, a - 6)

    def desk(self, y=65):
        self.rect(0, y, 198, 82 - y, "#6a3851")
        self.rect(0, y, 198, 2, L)
        self.rect(0, y + 5, 198, 2, INK)

    def city(
        self,
    ):
        for j in range(14):
            x = j * 16 - 6
            y = 18 + j * 29 % 37
            self.rect(x, y, 14, 60, "#1a2149")
            for k in range(3):
                for a in range(6):
                    if (a * 7 + j * 5 + k * 3) % 6 < 2:
                        self.rect(
                            x + k * 4 + 2,
                            y + a * 6 + 3,
                            2,
                            3,
                            "#475298" if (j + k) % 2 else "#77518c",
                        )

    # Поза, взгляд и знак над головой меняются независимо, поэтому один силуэт годится для разных ролей.
    def person(
        self, x, y, c=C, hair=INK, emotion="", gaze=1, glasses=False, hand=False, skin="#ffbd90"
    ):
        x = int(x)
        y = int(y) - (4 if 32 <= y <= 45 else 0) + round(math.sin(4 * self.t + x * 0.01))
        self.ellipse(x, y + 26, 19, 17, c, INK)
        self.rect(x - 18, y + 27, 37, 18, c, INK)
        self.rect(x - 14, y + 24, 5, 18, D)
        self.rect(x - 4, y + 9, 9, 9, skin, INK)
        self.ellipse(x - 14, y + 3, 4, 5, skin, INK)
        self.ellipse(x + 14, y + 3, 4, 5, skin, INK)
        self.ellipse(x, y, 15, 15, skin, INK)
        self.ellipse(x - 1, y - 10, 15, 7, hair, INK)
        self.rect(x - 15, y - 11, 5, 13, hair)
        self.rect(x + 10, y - 12, 5, 8, hair)
        self.rect(x - 7, y - 14, 10, 2, "#ffbd90" if hair != INK else B)
        blink = (int(self.t * 15) + x) % 54 < 2
        for side in [-1, 1]:
            xx = x + side * 6
            if glasses:
                self.rect(xx - 5, y - 3, 11, 9, D, INK)
                self.rect(xx - 4, y - 2, 9, 7, "#b2dcdf")
            self.line(
                xx - 3, y - 4, xx + 2, y - 4 - (side * 2 if emotion == "!" else 0), INK, 2
            )
            self.rect(xx - 1 + gaze, y + 1, 3, 1 if blink else 4, INK)
        if emotion == "!":
            self.ellipse(x + gaze, y + 9, 3, 3, INK)
            self.ellipse(x + gaze, y + 10, 2, 1, P)
        elif emotion == "+":
            self.draw.arc((x - 5, y + 3, x + 5, y + 10), 0, 180, INK, 2)
        else:
            self.line(x - 3, y + 9, x + 4, y + 9, INK, 2)
        if hand:
            X = x + gaze * 24
            Y0 = y + 11 + self.bob
            self.line(x + gaze * 12, y + 28, X, y + 26, INK, 10)
            self.line(X, y + 26, X, Y0, INK, 9)
            self.line(x + gaze * 12, y + 28, X, y + 26, c, 7)
            self.line(X, y + 26, X, Y0, c, 6)
            self.ellipse(X, Y0, 5, 5, skin, INK)

    # Предметы рисуем в координатах миниатюры, чтобы совмещать их с руками и поверхностью стола.
    def page(self, x, y, w=30, height=34):
        self.rect(x + 2, y + 2, w, height, INK)
        self.rect(x, y, w, height, W, INK)
        self.rect(x + 4, y + 5, w - 10, 3, P)
        for j in range(10, height - 3, 4):
            self.rect(x + 4, j + y, w - 10 - (j % 3) * 3, 1, B)

    def laptop(self, x, y, bad=False):
        self.rect(x - 23, y - 17, 46, 17, "#abb0cf", INK)
        self.rect(x - 20, y - 15, 40, 13, INK)
        if bad:
            self.text(x, y - 9, "ОШИБКА", P, 8, 39)
        else:
            for j in range(4):
                self.rect(
                    x - 17 + (j % 3) * 3,
                    y - 13 + j * 3,
                    9 + (j + int(self.t * 3)) % 4 * 4,
                    2,
                    [M, Y, V, C][j],
                )
        self.rect(x - 27, y - 2, 55, 4, W, INK)

    def cash(self, x, y):
        self.rect(x - 18, y - 9, 37, 19, G, INK)
        self.rect(x - 15, y - 6, 31, 13, G, D)
        self.ellipse(x, y, 7, 7, D)
        self.text(x, y - 1, "$", Y, 10)

    def clock(self, x, y, rad):
        self.ellipse(x, y, rad + 2, rad + 2, INK)
        self.ellipse(x, y, rad, rad, W)
        for j in range(12):
            self.ellipse(
                x + (rad - 3) * math.sin(j * math.pi / 6),
                y + (rad - 3) * math.cos(j * math.pi / 6),
                1,
                1,
                B,
            )
        self.line(
            x,
            y,
            x + (rad - 4) * math.sin(self.t * 2),
            y - (rad - 4) * math.cos(self.t * 2),
            P,
            2,
        )
        self.line(x, y, x - rad * 0.45, y - 4, D, 3)

    def stack(self, x, y, num):
        for z in range(num):
            left = x - 19 + z % 3 * 2
            self.rect(left, y - 5 * z - 5, 39, 6, [Y, W, M][z % 3], INK)
            self.rect(left + 4, y - 5 * z - 3, 17, 1, B)

    def robot(self, x, y, c):
        x = int(x)
        y = int(y) + self.bob
        self.rect(x - 10, y + 11, 22, 19, c, INK)
        self.rect(x - 13, y - 10, 27, 22, c, INK)
        self.rect(x - 10, y - 6, 21, 14, INK)
        for a in [-4, 4]:
            self.rect(x + a - 1, y - 2, 3, 4 if self.flash else 6, Y)
        self.line(x, y - 10, x, y - 15, INK, 2)
        self.ellipse(x, y - 15, 2, 2, P)
        self.rect(x - 6, y + 15, 12, 4, D)

    def top(self, label):
        self.tag(99, 10, label, Y, 188, 11)

    def crowd(self, n=3):
        for k in range(n):
            self.person(
                99 + (k - (n - 1) / 2) * min(52, 152 / max(1, n - 1)),
                41 + k % 2 * 6,
                [M, V, C, P, Y][k % 5],
                INK,
                "!" if k == 0 else "+",
                1 if k < n / 2 else -1,
                k == 0,
                k == 1,
            )
        self.desk()

    def sign(self, a, b, c=M):
        self.person(30, 43, V, INK, "!", 1, True, True)
        self.desk()
        self.rect(60, 17, 131, 58, INK)
        self.rect(63, 20, 125, 52, B)
        self.text(125, 35, a, W, 13, 117)
        self.text(125, 56, b, c, 14, 118)

    def car(self, x, y, c=Y, taxi=False):
        x = int(x)
        self.rect(x - 27, y - 12, 55, 15, c, INK)
        self.rect(x - 16, y - 23, 33, 13, c, INK)
        for k in (-13, 1):
            self.rect(x + k, y - 21, 12, 9, D)
        for k in (-17, 17):
            self.ellipse(x + k, y + 3, 6, 6, INK)
            self.ellipse(x + k, y + 3, 2, 2, W)
        self.rect(x + 20, y - 9, 6, 4, W)
        if taxi:
            self.rect(x - 7, y - 28, 15, 6, W, INK)
            self.rect(x - 3, y - 26, 3, 3, INK)
            self.rect(x + 3, y - 26, 3, 3, INK)

    def phone(self, x, y, words):
        self.rect(x - 34, y - 28, 69, 60, INK)
        self.rect(x - 31, y - 25, 63, 49, W)
        for j, z in enumerate(words):
            self.text(x, y - 15 + j * 15, z, D, 10, 59)
        self.ellipse(x, y + 27, 2, 2, M)
