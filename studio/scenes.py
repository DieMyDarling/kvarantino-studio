"""Миниатюры для студийного экрана и каталог доступных сцен на каждом языке."""

import functools
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

v = Path(__file__).resolve().parents[1]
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


# i задаёт сцену, t идёт в секундах от начала ролика, u показывает долю текущей сцены.
# Все вложенные функции рисуют в общей сетке 198 × 82 пикселя.
def frame(lang, i, t, u, label):
    img = Image.new("RGB", (198, 82), D)
    d = ImageDraw.Draw(img)
    sin = math.sin
    bob = round(1.25 * sin(t * 4))
    # Основное движение плавно заканчивается к середине сцены, оставляя время увидеть результат.
    h = min(1, u * 2.2)
    h = h * h * (3 - 2 * h)
    flash = int(t * 2.7) % 2

    # Pillow включает правую и нижнюю границы прямоугольника в заливку.
    def r(x, y, w, height, c, edge=None):
        d.rectangle((int(x), int(y), int(x + w - 1), int(y + height - 1)), c, edge)

    def o(x, y, a, b, c, edge=None):
        d.ellipse((int(x - a), int(y - b), int(x + a), int(y + b)), c, edge)

    def line(x, y, a, b, c, w=1):
        d.line((x, y, a, b), c, w)

    def poly(points, c, edge=INK):
        d.polygon(points, c, edge)

    # Уменьшаем кегль по фактической ширине надписи. Перевод может быть длиннее оригинала.
    def text(x, y, s, c=W, z=10, w=190):
        while z > 6 and ft(z).getlength(s) > w:
            z -= 1
        d.text(
            (x, y),
            s,
            c,
            font=ft(z),
            anchor="mm",
            stroke_width=1 if z >= 10 else 0,
            stroke_fill=INK,
        )

    def tag(x, y, s, c=Y, w=150, z=10):
        a = min(w, int(ft(z).getlength(s) + 12))
        r(x - a // 2, y - 8, a, 17, INK)
        r(x - a // 2, y - 8, 2, 17, c)
        text(x, y - 1, s, c, z, a - 6)

    def desk(y=65):
        r(0, y, 198, 82 - y, "#6a3851")
        r(0, y, 198, 2, L)
        r(0, y + 5, 198, 2, INK)

    def city():
        for j in range(14):
            x = j * 16 - 6
            y = 18 + j * 29 % 37
            r(x, y, 14, 60, "#1a2149")
            for k in range(3):
                for a in range(6):
                    if (a * 7 + j * 5 + k * 3) % 6 < 2:
                        r(
                            x + k * 4 + 2,
                            y + a * 6 + 3,
                            2,
                            3,
                            "#475298" if (j + k) % 2 else "#77518c",
                        )

    # Поза, взгляд и знак над головой меняются независимо, поэтому один силуэт годится для разных ролей.
    def person(
        x, y, c=C, hair=INK, emotion="", gaze=1, glasses=False, hand=False, skin="#ffbd90"
    ):
        x = int(x)
        y = int(y) - (4 if 32 <= y <= 45 else 0) + round(sin(4 * t + x * 0.01))
        o(x, y + 26, 19, 17, c, INK)
        r(x - 18, y + 27, 37, 18, c, INK)
        r(x - 14, y + 24, 5, 18, D)
        r(x - 4, y + 9, 9, 9, skin, INK)
        o(x - 14, y + 3, 4, 5, skin, INK)
        o(x + 14, y + 3, 4, 5, skin, INK)
        o(x, y, 15, 15, skin, INK)
        o(x - 1, y - 10, 15, 7, hair, INK)
        r(x - 15, y - 11, 5, 13, hair)
        r(x + 10, y - 12, 5, 8, hair)
        r(x - 7, y - 14, 10, 2, "#ffbd90" if hair != INK else B)
        blink = (int(t * 15) + x) % 54 < 2
        for side in [-1, 1]:
            xx = x + side * 6
            if glasses:
                r(xx - 5, y - 3, 11, 9, D, INK)
                r(xx - 4, y - 2, 9, 7, "#b2dcdf")
            line(xx - 3, y - 4, xx + 2, y - 4 - (side * 2 if emotion == "!" else 0), INK, 2)
            r(xx - 1 + gaze, y + 1, 3, 1 if blink else 4, INK)
        if emotion == "!":
            o(x + gaze, y + 9, 3, 3, INK)
            o(x + gaze, y + 10, 2, 1, P)
        elif emotion == "+":
            d.arc((x - 5, y + 3, x + 5, y + 10), 0, 180, INK, 2)
        else:
            line(x - 3, y + 9, x + 4, y + 9, INK, 2)
        if hand:
            X = x + gaze * 24
            Y0 = y + 11 + bob
            line(x + gaze * 12, y + 28, X, y + 26, INK, 10)
            line(X, y + 26, X, Y0, INK, 9)
            line(x + gaze * 12, y + 28, X, y + 26, c, 7)
            line(X, y + 26, X, Y0, c, 6)
            o(X, Y0, 5, 5, skin, INK)

    # Предметы рисуем в координатах миниатюры, чтобы совмещать их с руками и поверхностью стола.
    def page(x, y, w=30, height=34):
        r(x + 2, y + 2, w, height, INK)
        r(x, y, w, height, W, INK)
        r(x + 4, y + 5, w - 10, 3, P)
        for j in range(10, height - 3, 4):
            r(x + 4, j + y, w - 10 - (j % 3) * 3, 1, B)

    def laptop(x, y, bad=False):
        r(x - 23, y - 17, 46, 17, "#abb0cf", INK)
        r(x - 20, y - 15, 40, 13, INK)
        if bad:
            text(x, y - 9, "ОШИБКА", P, 8, 39)
        else:
            for j in range(4):
                r(
                    x - 17 + (j % 3) * 3,
                    y - 13 + j * 3,
                    9 + (j + int(t * 3)) % 4 * 4,
                    2,
                    [M, Y, V, C][j],
                )
        r(x - 27, y - 2, 55, 4, W, INK)

    def cash(x, y):
        r(x - 18, y - 9, 37, 19, G, INK)
        r(x - 15, y - 6, 31, 13, G, D)
        o(x, y, 7, 7, D)
        text(x, y - 1, "$", Y, 10)

    def clock(x, y, rad):
        o(x, y, rad + 2, rad + 2, INK)
        o(x, y, rad, rad, W)
        for j in range(12):
            o(
                x + (rad - 3) * sin(j * math.pi / 6),
                y + (rad - 3) * math.cos(j * math.pi / 6),
                1,
                1,
                B,
            )
        line(x, y, x + (rad - 4) * sin(t * 2), y - (rad - 4) * math.cos(t * 2), P, 2)
        line(x, y, x - rad * 0.45, y - 4, D, 3)

    def stack(x, y, num):
        for z in range(num):
            left = x - 19 + z % 3 * 2
            r(left, y - 5 * z - 5, 39, 6, [Y, W, M][z % 3], INK)
            r(left + 4, y - 5 * z - 3, 17, 1, B)

    def robot(x, y, c):
        x = int(x)
        y = int(y) + bob
        r(x - 10, y + 11, 22, 19, c, INK)
        r(x - 13, y - 10, 27, 22, c, INK)
        r(x - 10, y - 6, 21, 14, INK)
        for a in [-4, 4]:
            r(x + a - 1, y - 2, 3, 4 if flash else 6, Y)
        line(x, y - 10, x, y - 15, INK, 2)
        o(x, y - 15, 2, 2, P)
        r(x - 6, y + 15, 12, 4, D)

    # Город служит фоном. Выбранная сценка может перекрыть его своим интерьером.
    city()

    def top(label):
        tag(99, 10, label, Y, 188, 11)

    def crowd(n=3):
        for k in range(n):
            person(
                99 + (k - (n - 1) / 2) * min(52, 152 / max(1, n - 1)),
                41 + k % 2 * 6,
                [M, V, C, P, Y][k % 5],
                INK,
                "!" if k == 0 else "+",
                1 if k < n / 2 else -1,
                k == 0,
                k == 1,
            )
        desk()

    def sign(a, b, c=M):
        person(30, 43, V, INK, "!", 1, True, True)
        desk()
        r(60, 17, 131, 58, INK)
        r(63, 20, 125, 52, B)
        text(125, 35, a, W, 13, 117)
        text(125, 56, b, c, 14, 118)

    def car(x, y, c=Y, taxi=False):
        x = int(x)
        r(x - 27, y - 12, 55, 15, c, INK)
        r(x - 16, y - 23, 33, 13, c, INK)
        for k in (-13, 1):
            r(x + k, y - 21, 12, 9, D)
        for k in (-17, 17):
            o(x + k, y + 3, 6, 6, INK)
            o(x + k, y + 3, 2, 2, W)
        r(x + 20, y - 9, 6, 4, W)
        if taxi:
            r(x - 7, y - 28, 15, 6, W, INK)
            r(x - 3, y - 26, 3, 3, INK)
            r(x + 3, y - 26, 3, 3, INK)

    def phone(x, y, words):
        r(x - 34, y - 28, 69, 60, INK)
        r(x - 31, y - 25, 63, 49, W)
        for j, z in enumerate(words):
            text(x, y - 15 + j * 15, z, D, 10, 59)
        o(x, y + 27, 2, 2, M)

    # У бассейна границы фотографии решают, что из происходящего увидит зритель в ленте.
    def ru_pool():
        if i in ("shift", "pay"):
            person(57, 44, P, L, "", 1, False, True)
            desk()
            laptop(96, 69)
            if i == "pay":
                cash(160, 54 - int(h * 17))
                text(158, 64, "− 1/3", P, 13)
            else:
                clock(149, 42, 22)
            top("ПЕРВЫЙ ПЛАТЁЖ" if i == "pay" else "ЕЩЁ ОДНА СМЕНА")
        elif i == "clock":
            person(48, 43, V, INK, "!", 1)
            clock(136, 45, 28)
            top("07:00" if u < 0.65 else "УЖЕ ПОРА")
        else:
            r(0, 0, 198, 82, "#6497d5")
            o(170, 26, 14, 14, Y)
            if i in ("hotel", "post", "feed", "sun"):
                r(3, 16, 71, 48, L, INK)
                for x in range(9, 70, 15):
                    for y in (22, 35, 48):
                        r(x, y, 10, 9, D, INK)
                        r(x, y, 7, 2, W)
                text(38, 14, "★★★★★", Y, 11)
            r(0, 53, 198, 10, W)
            if i in ("bucket", "clean"):
                bx = 39 if i == "bucket" else 21 + int(50 * h)
                if i == "clean":
                    person(bx + 8, 35, G, INK, "", 1, True)
                r(bx - 10, 46, 19, 16, Y, INK)
                r(bx - 12, 44, 23, 5, L, INK)
            person(
                112,
                32 + int(27 * h) if i in ("bucket", "clean", "pool") else 45,
                P,
                L,
                "+",
                -1,
                False,
                True,
            )
            r(0, 62, 198, 22, "#1f90ba")
            for x in range(-8, 198, 21):
                r(x + int(t * 14) % 21, 69 + int(4 * sin(x + t)), 14, 2, M)
            if i in ("phone", "crop", "post", "feed"):
                for x in (12, 182):
                    for y in (21, 73):
                        line(x, y, x + (-10 if x > 50 else 10), y, W, 2)
                        line(x, y, x, y + (8 if y < 44 else -8), W, 2)
                if flash:
                    o(172, 29, 4, 4, P)
            top(
                {
                    "bucket": "ДУБЛЬ 1",
                    "clean": "ДУБЛЬ 2",
                    "phone": "● ЗАПИСЬ",
                    "post": "ВРЕМЯ ДЛЯ СЕБЯ",
                    "crop": "А ГДЕ ОТЕЛЬ?",
                    "hotel": "1 НОЧЬ • 3 ПЛАТЕЖА",
                    "feed": "00:08",
                    "pool": "ВОСКРЕСЕНЬЕ",
                    "sun": "БАССЕЙН",
                }[i]
            )

    # Индонезийская версия сохраняет те же этапы съёмки и публикации.
    def id_pool():
        if i in ("shift", "pay"):
            person(57, 44, P, L, "", 1, False, True)
            desk()
            laptop(96, 69)
            if i == "pay":
                cash(160, 54 - int(h * 17))
                text(158, 64, "− 1/3", P, 13)
            else:
                clock(149, 42, 22)
            top("CICILAN PERTAMA" if i == "pay" else "LEMBUR LAGI")
        elif i == "clock":
            person(48, 43, V, INK, "!", 1)
            clock(136, 45, 28)
            top("07:00" if u < 0.65 else "WAKTUNYA PULANG")
        else:
            r(0, 0, 198, 82, "#6497d5")
            o(170, 26, 14, 14, Y)
            if i in ("hotel", "post", "feed", "sun"):
                r(3, 16, 71, 48, L, INK)
                for x in range(9, 70, 15):
                    for y in (22, 35, 48):
                        r(x, y, 10, 9, D, INK)
                        r(x, y, 7, 2, W)
                text(38, 14, "★★★★★", Y, 11)
            r(0, 53, 198, 10, W)
            if i in ("bucket", "clean"):
                bx = 39 if i == "bucket" else 21 + int(50 * h)
                if i == "clean":
                    person(bx + 8, 35, G, INK, "", 1, True)
                r(bx - 10, 46, 19, 16, Y, INK)
                r(bx - 12, 44, 23, 5, L, INK)
            person(
                112,
                32 + int(27 * h) if i in ("bucket", "clean", "pool") else 45,
                P,
                L,
                "+",
                -1,
                False,
                True,
            )
            r(0, 62, 198, 22, "#1f90ba")
            for x in range(-8, 198, 21):
                r(x + int(t * 14) % 21, 69 + int(4 * sin(x + t)), 14, 2, M)
            if i in ("phone", "crop", "post", "feed"):
                for x in (12, 182):
                    for y in (21, 73):
                        line(x, y, x + (-10 if x > 50 else 10), y, W, 2)
                        line(x, y, x, y + (8 if y < 44 else -8), W, 2)
                if flash:
                    o(172, 29, 4, 4, P)
            top(
                {
                    "bucket": "TAKE 1",
                    "clean": "TAKE 2",
                    "phone": "● REKAM",
                    "post": "WAKTU BUAT DIRI SENDIRI",
                    "crop": "HOTELNYA MANA?",
                    "hotel": "1 MALAM • 3 CICILAN",
                    "feed": "00:08",
                    "pool": "MINGGU",
                    "sun": "KOLAM RENANG",
                }[i]
            )

    # В эпизоде с такси оставляем оба варианта пути в одном кадре для сравнения времени.
    def ru_taxi():
        if i in ("old", "train", "cow"):
            r(0, 49, 198, 33, G)
            if i == "cow":
                for x in (100, 118, 143, 152):
                    r(x, 55, 4, 16, INK)
                o(125, 48, 35, 16, W, INK)
                o(119, 48, 11, 9, INK)
                o(145, 41, 7, 6, INK)
                o(88, 42 + bob, 15, 14, W, INK)
                o(86, 48 + bob, 12, 6, P, INK)
                for x in (82, 94):
                    o(x, 38 + bob, 2, 2, INK)
                    line(x, 30 + bob, x + (-5 if x == 82 else 5), 24 + bob, Y, 3)
                person(30, 46, C, INK, "!", 1, True)
                top("КОНЕЧНАЯ?")
            else:
                r(0, 69, 198, 6, INK)
                for x in range(-170, 210, 84):
                    a = x + round(80 * h)
                    r(a, 28, 82, 38, W, INK)
                    r(a, 55, 82, 5, P)
                    for k in range(4):
                        r(a + 6 + k * 18, 34, 13, 13, B, INK)
                    for k in (12, 65):
                        o(a + k, 66, 5, 5, INK)
                top("2 ЧАСА В ДОРОГЕ")
        elif i == "lift":
            person(40, 45, V, INK, "!", 1, True)
            r(80, 21, 98, 60, INK)
            q = int(16 * abs(sin(5 * t)))
            for x in (83 - q, 130 + q):
                r(x, 25, 45, 54, "#9da6c9", B)
            top("ЭТАЖ " + str(9 - int(8 * u)))
        elif i in ("compare", "timer", "late", "calendar"):
            sign(
                "БЫЛО 2 ЧАСА" if i == "compare" else "НОРМА 9 МИН",
                "11 МИНУТ!" if i != "calendar" else "3 МЕСЯЦА",
                P,
            )
        elif i == "coffee":
            person(55, 44, M, INK, "+", 1, True, True)
            desk()
            r(93, 46, 29, 23, W, INK)
            r(89, 42, 37, 5, Y, INK)
            for x in range(97, 118, 7):
                line(x, 39, x + 3, 30 + bob, W, 2)
            clock(160, 44, 21)
            top("9 МИНУТ")
        else:
            r(0, 51, 198, 33, B)
            for x in range(0, 198, 26):
                r(x, 66, 14, 3, W)
            for x in (6, 154):
                r(x, 21, 38, 38, L, INK)
                r(x + 11, 38, 16, 21, D)
                text(x + 19, 30, "ДОМ" if x < 40 else "ОФИС", INK, 8, 35)
            if i in ("taxi", "eta"):
                car(73 + 42 * h, 67, Y, True)
            else:
                r(96, 22, 5, 47, INK)
                r(89, 22, 19, 27, INK)
                o(98, 30, 5, 5, P)
                o(98, 42, 5, 5, G if i == "street" and h > 0.8 else B)
            top("ПОДАЧА • 2 МИН" if i == "eta" else "ЧЕРЕЗ ДОРОГУ")

    # Метки времени и подписи маршрута здесь рассчитаны на индонезийский текст.
    def id_taxi():
        if i in ("old", "train", "cow"):
            r(0, 49, 198, 33, G)
            if i == "cow":
                for x in (100, 118, 143, 152):
                    r(x, 55, 4, 16, INK)
                o(125, 48, 35, 16, W, INK)
                o(119, 48, 11, 9, INK)
                o(145, 41, 7, 6, INK)
                o(88, 42 + bob, 15, 14, W, INK)
                o(86, 48 + bob, 12, 6, P, INK)
                for x in (82, 94):
                    o(x, 38 + bob, 2, 2, INK)
                    line(x, 30 + bob, x + (-5 if x == 82 else 5), 24 + bob, Y, 3)
                person(30, 46, C, INK, "!", 1, True)
                top("STASIUN TERAKHIR?")
            else:
                r(0, 69, 198, 6, INK)
                for x in range(-170, 210, 84):
                    a = x + round(80 * h)
                    r(a, 28, 82, 38, W, INK)
                    r(a, 55, 82, 5, P)
                    for k in range(4):
                        r(a + 6 + k * 18, 34, 13, 13, B, INK)
                    for k in (12, 65):
                        o(a + k, 66, 5, 5, INK)
                top("2 JAM DI JALAN")
        elif i == "lift":
            person(40, 45, V, INK, "!", 1, True)
            r(80, 21, 98, 60, INK)
            q = int(16 * abs(sin(5 * t)))
            for x in (83 - q, 130 + q):
                r(x, 25, 45, 54, "#9da6c9", B)
            top("LANTAI " + str(9 - int(8 * u)))
        elif i in ("compare", "timer", "late", "calendar"):
            sign(
                "DULU 2 JAM" if i == "compare" else "BIASANYA 9 MENIT",
                "11 MENIT!" if i != "calendar" else "3 BULAN",
                P,
            )
        elif i == "coffee":
            person(55, 44, M, INK, "+", 1, True, True)
            desk()
            r(93, 46, 29, 23, W, INK)
            r(89, 42, 37, 5, Y, INK)
            for x in range(97, 118, 7):
                line(x, 39, x + 3, 30 + bob, W, 2)
            clock(160, 44, 21)
            top("9 MENIT")
        else:
            r(0, 51, 198, 33, B)
            for x in range(0, 198, 26):
                r(x, 66, 14, 3, W)
            for x in (6, 154):
                r(x, 21, 38, 38, L, INK)
                r(x + 11, 38, 16, 21, D)
                text(x + 19, 30, "RUMAH" if x < 40 else "KANTOR", INK, 8, 35)
            if i in ("taxi", "eta"):
                car(73 + 42 * h, 67, Y, True)
            else:
                r(96, 22, 5, 47, INK)
                r(89, 22, 19, 27, INK)
                o(98, 30, 5, 5, P)
                o(98, 42, 5, 5, G if i == "street" and h > 0.8 else B)
            top("TIBA 2 MENIT LAGI" if i == "eta" else "TINGGAL NYEBERANG")

    # Ноты связывают один и тот же трек в списке записей и в сцене со слушателями.
    def ru_radio():
        def notes(x, y):
            for j in range(3):
                a = x + 22 * j
                b = y + int(4 * sin(6 * t + j * 2))
                o(a, b, 5, 3, [Y, P, M][j])
                r(a + 4, b - 12, 2, 13, W)
                r(a + 4, b - 13, 6, 3, W)

        if i in ("tracks", "download", "history", "retry"):
            person(32, 42, V, INK, "!" if i == "retry" else "", 1, True)
            desk()
            r(60, 14, 134, 62, INK)
            for j in range(2):
                b = 31 + j * 25
                text(93, b, ("МИЛА", "ТРЕК 2")[j], W, 10, 54)
                r(122, b - 7, 67, 14, B)
                if not j:
                    r(124, b - 5, 62, 10, M)
                elif i == "retry":
                    text(155, b, "ЗАНОВО?", P, 10, 61)
                else:
                    r(124, b - 5, 9 + int(7 * h), 10, Y)
            top("15 ЛЕТ ОПЫТА" if i == "retry" else "ДВА ТРЕКА")
        elif i in ("crowd", "three", "sing", "stage", "loop"):
            for j in range(6):
                r(15 + j * 31, 0, 4, 52, B)
                o(16 + j * 31, 21, 4, 4, [Y, P, M][(j + flash) % 3])
            if i == "stage":
                person(97, 38, P, L, "+", 1, False, True)
                notes(134, 47)
            else:
                notes(72, 32)
            for j in range(
                {"crowd": 2, "three": 3, "sing": 6, "stage": 7, "loop": int(3 + 4 * h)}[i]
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
                                "loop": int(3 + 4 * h),
                            }[i]
                            - 1
                        )
                        / 2
                    )
                    * 27
                )
                y = 62 + int(5 * sin(t * 6 + j))
                o(x, y, 11, 12, INK)
                r(x - 12, y + 10, 24, 19, INK)
                line(x + 5, y + 14, x + 15, y - 10, INK, 5)
            top(
                {
                    "crowd": "ПЕРВЫЙ ЭФИР",
                    "three": "ЕЩЁ РАЗ!",
                    "sing": "ПРИПЕВ ХОРОМ",
                    "stage": "МИЛА • ЖИВОЙ ЗВУК",
                    "loop": "ЭФИР → СЛУШАТЕЛИ",
                }[i]
            )
        else:
            person(92, 42, V, INK, "+", 1, True, True)
            desk()
            notes(13, 44)
            for x in (65, 133):
                o(x, 67, 22, 10, INK, W)
                o(x + int(7 * sin(t * 5)), 65, 5, 3, P)
            top("ИНТЕРВЬЮ" if i in ("interview", "mic") else "ПЯТНИЦА • DJ")

    # Повторяем рисунок нот в локализованной версии, чтобы песню узнавали без звука.
    def id_radio():
        def notes(x, y):
            for j in range(3):
                a = x + 22 * j
                b = y + int(4 * sin(6 * t + j * 2))
                o(a, b, 5, 3, [Y, P, M][j])
                r(a + 4, b - 12, 2, 13, W)
                r(a + 4, b - 13, 6, 3, W)

        if i in ("tracks", "download", "history", "retry"):
            person(32, 42, V, INK, "!" if i == "retry" else "", 1, True)
            desk()
            r(60, 14, 134, 62, INK)
            for j in range(2):
                b = 31 + j * 25
                text(93, b, ("MILA", "LAGU 2")[j], W, 10, 54)
                r(122, b - 7, 67, 14, B)
                if not j:
                    r(124, b - 5, 62, 10, M)
                elif i == "retry":
                    text(155, b, "ULANG?", P, 10, 61)
                else:
                    r(124, b - 5, 9 + int(7 * h), 10, Y)
            top("15 TAHUN PENGALAMAN" if i == "retry" else "DUA LAGU")
        elif i in ("crowd", "three", "sing", "stage", "loop"):
            for j in range(6):
                r(15 + j * 31, 0, 4, 52, B)
                o(16 + j * 31, 21, 4, 4, [Y, P, M][(j + flash) % 3])
            if i == "stage":
                person(97, 38, P, L, "+", 1, False, True)
                notes(134, 47)
            else:
                notes(72, 32)
            for j in range(
                {"crowd": 2, "three": 3, "sing": 6, "stage": 7, "loop": int(3 + 4 * h)}[i]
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
                                "loop": int(3 + 4 * h),
                            }[i]
                            - 1
                        )
                        / 2
                    )
                    * 27
                )
                y = 62 + int(5 * sin(t * 6 + j))
                o(x, y, 11, 12, INK)
                r(x - 12, y + 10, 24, 19, INK)
                line(x + 5, y + 14, x + 15, y - 10, INK, 5)
            top(
                {
                    "crowd": "PERTAMA DIPUTAR",
                    "three": "LAGI!",
                    "sing": "NYANYI BARENG",
                    "stage": "MILA • LIVE",
                    "loop": "DIPUTAR → DIDENGAR",
                }[i]
            )
        else:
            person(92, 42, V, INK, "+", 1, True, True)
            desk()
            notes(13, 44)
            for x in (65, 133):
                o(x, 67, 22, 10, INK, W)
                o(x + int(7 * sin(t * 5)), 65, 5, 3, P)
            top("WAWANCARA" if i in ("interview", "mic") else "JUMAT • DJ")

    # После обсуждения в чате показываем, что происходит с самим парковочным местом.
    def ru_parking():
        if i in ("chat", "key", "price"):
            if i == "price":
                sign("СТОЯНКА", "300 ₽ В СУТКИ", Y)
            elif i == "key":
                person(52, 43, V, INK, "!", 1, True, True)
                desk()
                o(112, 41 + bob, 10, 10, Y, INK)
                o(112, 41 + bob, 5, 5, D)
                r(120, 38 + bob, 48, 6, Y)
                r(145, 42 + bob, 6, 10, Y)
                r(159, 42 + bob, 7, 10, Y)
                top("КЛЮЧИ")
            else:
                person(43, 41, C, INK, "!", 1, True, True)
                desk()
                phone(131, 48, ["ЧАТ ДОМА", "ЧЬЯ", "МАШИНА?"])
        else:
            r(0, 46, 198, 36, "#555678")
            for x in [1, 66, 131, 196]:
                r(x, 46, 2, 36, W)
            for k in range(3):
                if i == "paid" or k == 1 and i in ("guest", "wait"):
                    continue
                x = 34 + 65 * k
                if k == 1 and i == "last":
                    x -= int(176 * (1 - h))
                car(x, 62, [M, P if i != "swap" else Y, V][k])
            if i in ("guest", "wait"):
                car(99, 65, Y)
            top(
                {
                    "paid": "ПЛАТНАЯ • 300 ₽",
                    "last": "ПОСЛЕДНЕЕ МЕСТО",
                    "guest": "БРАТ ПРИЕХАЛ",
                    "full": "СВОБОДНО 0",
                    "wait": "СТОЙ!",
                    "swap": "МЕСТО ДЛЯ ГОСТЯ",
                }[i]
            )

    # Сохраняем положение машин при переходе от ожидания к появлению гостя.
    def id_parking():
        if i in ("chat", "key", "price"):
            if i == "price":
                sign("PARKIR", "Rp50.000/HARI", Y)
            elif i == "key":
                person(52, 43, V, INK, "!", 1, True, True)
                desk()
                o(112, 41 + bob, 10, 10, Y, INK)
                o(112, 41 + bob, 5, 5, D)
                r(120, 38 + bob, 48, 6, Y)
                r(145, 42 + bob, 6, 10, Y)
                r(159, 42 + bob, 7, 10, Y)
                top("KUNCI")
            else:
                person(43, 41, C, INK, "!", 1, True, True)
                desk()
                phone(131, 48, ["GRUP RT", "MOBIL", "SIAPA?"])
        else:
            r(0, 46, 198, 36, "#555678")
            for x in [1, 66, 131, 196]:
                r(x, 46, 2, 36, W)
            for k in range(3):
                if i == "paid" or k == 1 and i in ("guest", "wait"):
                    continue
                x = 34 + 65 * k
                if k == 1 and i == "last":
                    x -= int(176 * (1 - h))
                car(x, 62, [M, P if i != "swap" else Y, V][k])
            if i in ("guest", "wait"):
                car(99, 65, Y)
            top(
                {
                    "paid": "BAYAR • Rp50.000",
                    "last": "TINGGAL SATU",
                    "guest": "KAKAK DATANG",
                    "full": "PENUH",
                    "wait": "TUNGGU!",
                    "swap": "PARKIR TAMU",
                }[i]
            )

    # Книга и закладка должны оставаться узнаваемыми при смене плана.
    def ru_books():
        def book(x, y):
            r(x - 20, y - 12, 41, 28, P, INK)
            r(x - 18, y - 15, 36, 28, W, INK)
            r(x - 1, y - 13, 2, 26, L)
            for k in range(4):
                for u0 in (-15, 4):
                    r(x + u0, y - 10 + 5 * k, 11, 2, B)
            r(x + 9, y - 18, 5, 13, Y)

        if i in ("throw", "missing", "pocket", "book"):
            person(41, 40, M, L, "!", 1, False, True)
            desk()
            if i == "throw":
                r(174, 0, 24, 65, B)
                book(80 + int(73 * h), 54 - int(22 * sin(h * 3.14)))
            elif i == "missing":
                r(82, 22, 43, 44, L, INK)
                r(88, 25, 32, 40, INK)
                text(104, 46, "?", Y, 22)
                book(156, 56)
            else:
                book(132, 48)
                r(139, 22 + int(h * 24), 7, 24, Y, INK)
            top(
                {
                    "throw": "КОНЕЦ",
                    "missing": "А БРАТ ГДЕ?",
                    "book": "КНИЖНЫЙ КЛУБ",
                    "pocket": "ЗАКЛАДКА",
                }[i]
            )
        elif i in ("tea", "cup", "whisper", "group"):
            if i == "group":
                crowd(4)
            else:
                person(41, 43, M, L, "", 1)
                person(
                    151 - int(34 * h) if i == "whisper" else 151,
                    43,
                    V,
                    INK,
                    "!",
                    -1,
                    True,
                )
                desk()
                r(78, 46, 32, 23, W, INK)
                o(93, 46, 16, 4, L, INK)
                for x in (86, 95, 103):
                    line(x, 40, x + 3, 31 + bob, W, 2)
            top(
                "ВКУСНЫЙ ЧАЙ"
                if i == "cup"
                else "А БРАТ ГДЕ?"
                if i == "whisper"
                else "У ЧАЙНИКА"
            )
        else:
            crowd(3)
            book(53, 68)
            line(129, 77, 118, 49, INK, 4)
            o(118, 48, 6, 6, B, W)
            top(
                "АПЛОДИСМЕНТЫ"
                if i == "clap"
                else "ЕСТЬ ВОПРОСЫ?"
                if i == "mic"
                else "ВСТРЕЧА С АВТОРОМ"
            )

    # В сценах с книгой локализуем и короткие надписи на предметах.
    def id_books():
        def book(x, y):
            r(x - 20, y - 12, 41, 28, P, INK)
            r(x - 18, y - 15, 36, 28, W, INK)
            r(x - 1, y - 13, 2, 26, L)
            for k in range(4):
                for u0 in (-15, 4):
                    r(x + u0, y - 10 + 5 * k, 11, 2, B)
            r(x + 9, y - 18, 5, 13, Y)

        if i in ("throw", "missing", "pocket", "book"):
            person(41, 40, M, L, "!", 1, False, True)
            desk()
            if i == "throw":
                r(174, 0, 24, 65, B)
                book(80 + int(73 * h), 54 - int(22 * sin(h * 3.14)))
            elif i == "missing":
                r(82, 22, 43, 44, L, INK)
                r(88, 25, 32, 40, INK)
                text(104, 46, "?", Y, 22)
                book(156, 56)
            else:
                book(132, 48)
                r(139, 22 + int(h * 24), 7, 24, Y, INK)
            top(
                {
                    "throw": "TAMAT",
                    "missing": "KAKAKNYA MANA?",
                    "book": "KLUB BUKU",
                    "pocket": "PEMBATAS BUKU",
                }[i]
            )
        elif i in ("tea", "cup", "whisper", "group"):
            if i == "group":
                crowd(4)
            else:
                person(41, 43, M, L, "", 1)
                person(
                    151 - int(34 * h) if i == "whisper" else 151,
                    43,
                    V,
                    INK,
                    "!",
                    -1,
                    True,
                )
                desk()
                r(78, 46, 32, 23, W, INK)
                o(93, 46, 16, 4, L, INK)
                for x in (86, 95, 103):
                    line(x, 40, x + 3, 31 + bob, W, 2)
            top(
                "TEHNYA ENAK"
                if i == "cup"
                else "KAKAKNYA MANA?"
                if i == "whisper"
                else "SAAT ISTIRAHAT"
            )
        else:
            crowd(3)
            book(53, 68)
            line(129, 77, 118, 49, INK, 4)
            o(118, 48, 6, 6, B, W)
            top(
                "TEPUK TANGAN"
                if i == "clap"
                else "ADA PERTANYAAN?"
                if i == "mic"
                else "TEMU PENULIS"
            )

    # Движение автобуса задаётся одной координатой, чтобы корпус и колёса сдвигались вместе.
    def ru_bus():
        def bus(x):
            x = int(x)
            r(x, 30, 85, 37, Y, INK)
            r(x, 54, 85, 6, P)
            for q in range(5):
                r(x + 4 + q * 16, 34, 13, 15, D, INK)
                r(x + 6 + q * 16, 36, 6, 3, C)
            for q in (16, 70):
                o(x + q, 67, 7, 7, INK)
                o(x + q, 67, 3, 3, W)

        if i in ("stop", "bus", "route", "watch", "door", "sleep", "shop"):
            r(0, 65, 198, 17, B)
            o(177, 18, 10, 10, W)
            o(181, 14, 9, 9, D)
            if i in ("door", "shop", "sleep"):
                r(6, 23, 99, 48, L, INK)
                r(10, 34, 49, 31, Y, INK)
                r(65, 34, 31, 36, D, INK)
                text(55, 27, "ПРОДУКТЫ", INK, 9)
                person(143, 44, M, L, "!", -1, False, True)
                top("23:10 • ЗАКРЫТО" if i != "shop" else "ХЛЕБ В 23:00")
            elif i == "watch":
                clock(45, 46, 26)
                person(139, 45, M, L, "!", -1, False, True)
                top("23:10")
            else:
                person(21 + int(h * 13), 44, M, L, "!", 1)
                r(57, 30, 4, 42, W)
                r(46, 22, 27, 17, C, INK)
                text(59, 31, "А", W, 12)
                if i != "stop":
                    bus(89 + int(110 * h) if i == "bus" else 201 - int(114 * h))
                top("23:30 • НОВЫЙ РЕЙС" if i == "route" else "ПОСЛЕДНИЙ • 23:00")
        elif i in ("hall", "group", "shift"):
            crowd(5)
            top("КОНЕЦ СМЕНЫ" if i == "group" else "НУЖЕН АВТОБУС!")
        elif i == "date":
            sign("ТРАДИЦИИ", "3-й ГОД", Y)
        else:
            person(101, 44, C, INK, "!", 1, True, True)
            desk()
            r(50, 64, 98, 18, L, INK)
            text(99, 72, "ДЕПУТАТ", INK, 10)
            line(77, 69, 72, 47, INK, 4)
            o(72, 47, 5, 5, B, W)
            top("НЕ ОТДАДИМ!" if i == "mic" else "ЧАСЫ ПРИЁМА")

    # Для местного расписания и реплик используем те же ключи событий.
    def id_bus():
        def bus(x):
            x = int(x)
            r(x, 30, 85, 37, Y, INK)
            r(x, 54, 85, 6, P)
            for q in range(5):
                r(x + 4 + q * 16, 34, 13, 15, D, INK)
                r(x + 6 + q * 16, 36, 6, 3, C)
            for q in (16, 70):
                o(x + q, 67, 7, 7, INK)
                o(x + q, 67, 3, 3, W)

        if i in ("stop", "bus", "route", "watch", "door", "sleep", "shop"):
            r(0, 65, 198, 17, B)
            o(177, 18, 10, 10, W)
            o(181, 14, 9, 9, D)
            if i in ("door", "shop", "sleep"):
                r(6, 23, 99, 48, L, INK)
                r(10, 34, 49, 31, Y, INK)
                r(65, 34, 31, 36, D, INK)
                text(55, 27, "TOKO", INK, 9)
                person(143, 44, M, L, "!", -1, False, True)
                top("23.10 • TUTUP" if i != "shop" else "BELI ROTI • 23.00")
            elif i == "watch":
                clock(45, 46, 26)
                person(139, 45, M, L, "!", -1, False, True)
                top("23:10")
            else:
                person(21 + int(h * 13), 44, M, L, "!", 1)
                r(57, 30, 4, 42, W)
                r(46, 22, 27, 17, C, INK)
                text(59, 31, "BUS", W, 9)
                if i != "stop":
                    bus(89 + int(110 * h) if i == "bus" else 201 - int(114 * h))
                top("23.30 • BUS BARU" if i == "route" else "BUS TERAKHIR • 23.00")
        elif i in ("hall", "group", "shift"):
            crowd(5)
            top("PULANG KERJA" if i == "group" else "KAMI BUTUH BUS!")
        elif i == "date":
            sign("TRADISI", "TAHUN KE-3", Y)
        else:
            person(101, 44, C, INK, "!", 1, True, True)
            desk()
            r(50, 64, 98, 18, L, INK)
            text(99, 72, "ANGGOTA DPRD", INK, 10)
            line(77, 69, 72, 47, INK, 4)
            o(72, 47, 5, 5, B, W)
            top("PERTAHANKAN!" if i == "mic" else "JAM KUNJUNGAN")

    # На собеседовании различаем кандидатов по одежде даже в кадрах без подписей.
    def id_interview():
        def guy(x, suit=True, smile=False):
            person(x, 43, C if suit else P, INK, "+" if smile else "", 1, False, smile)
            if suit:
                poly([(x - 9, 55), (x + 9, 55), (x, 76)], W)
                poly([(x, 57), (x + 3, 61), (x + 2, 69), (x - 2, 69), (x - 3, 61)], P)
            else:
                for y in (63, 70):
                    r(x - 16, y, 34, 3, Y)

        if i in ("late", "both", "halo"):
            for k in range(2):
                x = 43 + k * 112
                guy(x, k == 0, k == 0)
                tag(
                    x,
                    11,
                    ["+5 MENIT", "+5 MENIT"][k]
                    if i == "late"
                    else (["TELITI", "RAGU-RAGU"][k] if i == "both" else ["+1", "−1"][k]),
                    M if k == 0 else P,
                    82,
                )
            clock(99, 43, 16)
            if i == "halo":
                d.ellipse((22, 18 + bob, 65, 26 + bob), outline=Y, width=3)
        elif i in ("minus", "score", "five", "test"):
            person(40, 45, V, L, "!" if i == "minus" else "", 1, True, True)
            desk()
            r(82, 7, 105, 69, W, INK)
            r(85, 10, 99, 14, B)
            text(135, 16, "PENILAIAN", Y)
            if i == "five":
                for k in range(5):
                    r(91, 28 + 9 * k, 58, 3, C if k != 4 else L)
                    if k < round(4 * min(u * 1.5, 1)):
                        text(169, 29 + k * 9, "✓", G, 11)
                tag(41, 11, "BARU BACA", Y, 79)
            else:
                for k in range(2):
                    r(88, 27 + k * 21, 92, 19, D)
                    text(117, 36 + k * 21, ["JAS", "SWETER"][k], W, 10, 55)
                    if i != "test" and (not k or h > 0.4):
                        text(164, 36 + k * 21, ["0", "−1"][k], [M, P][k], 13)
        elif i in ("monday", "pass", "lateagain", "face", "reveal"):
            guy(52, False, i == "monday")
            desk(74)
            if i != "reveal":
                x = 144 - int(121 * h) if i == "pass" else 152
                person(x, 42, V, L, "!", -1, True, True)
            else:
                r(112, 20, 76, 53, INK)
                r(116, 24, 68, 45, B)
                text(150, 45, "SWETER", Y, 12, 66)
            top(
                {
                    "monday": "08.50 · SENIN",
                    "pass": "LEWAT BEGITU AJA",
                    "lateagain": "TELAT LAGI?",
                    "face": "SIAPA, YA?",
                    "reveal": "ORANG YANG SAMA",
                }[i]
            )
        else:
            suit = i not in ("other", "sweater")
            guy(
                35 + round(21 * h) if i in ("suit", "sweater") else 44,
                suit,
                suit and i not in ("think", "why"),
            )
            person(154, 42, V, L, "+" if suit else "!", -1, True, suit)
            desk(73)
            if i in ("think", "other", "why"):
                clock(99, 46, 18)
            else:
                page(84, 44)
            top(
                {
                    "suit": "SALAH GEDUNG",
                    "sweater": "SALAH GEDUNG",
                    "sorry": "MAAF YA, MAS",
                    "boss": "SUSAH DICARI",
                    "why": "KOK BISA?",
                    "think": "1 MENIT",
                    "other": "1 MENIT",
                    "hired": "DITERIMA",
                }[i]
            )

    # Количество пачек в тележке и на полке показывает, как возникает дефицит.
    def id_rice():
        def rice(x, y):
            poly(
                [
                    (x - 9, y),
                    (x - 8, y - 14),
                    (x - 5, y - 18),
                    (x - 8, y - 22),
                    (x + 8, y - 22),
                    (x + 5, y - 18),
                    (x + 9, y - 14),
                    (x + 10, y),
                ],
                W,
            )
            r(x - 8, y - 20, 16, 3, G)
            r(x - 7, y - 13, 15, 9, P)
            o(x, y - 9, 3, 3, W)

        def rack(num):
            r(75, 22, 116, 55, L, INK)
            r(78, 24, 110, 50, INK)
            for row in (0, 1):
                r(78, 46 + 27 * row, 110, 4, L)
                for k in range(5):
                    if k + row * 5 < num:
                        rice(89 + k * 22, 46 + row * 27)

        if i in ("cart", "neighbor", "four", "look", "six", "wife"):
            who = i in ("neighbor", "four", "look")
            person(
                37,
                45,
                G if who else V,
                L if who else INK,
                "!" if not who else "",
                1,
                who,
                True,
            )
            x = 128 - int(12 * h)
            for side in (-33, 33):
                o(x + side, 75, 5, 5, INK)
                o(x + side, 75, 2, 2, W)
            line(x - 40, 46, x - 52, 33, W, 3)
            line(x - 52, 33, x - 65, 33, W, 3)
            n = 4 if who else 6
            for k in range(n):
                rice(
                    x - 29 + 21 * (k % 4),
                    62 - (k // 4) * 20 - (int((1 - h) * 25) if k == n - 1 else 0),
                )
            for k in range(9):
                r(x - 41 + k * 10, 47, 2, 19, C)
            for y in (46, 57, 66):
                r(x - 42, y, 85, 2, C)
            top("PAK DARTO · 4" if who else "6 KANTONG?!" if i == "wife" else "6 KANTONG")
        elif i in ("chat", "one", "reply", "thanks", "proof", "photo"):
            person(41, 44, V, INK, "+" if i in ("thanks", "photo") else "!", 1, True, True)
            phone(
                131,
                43,
                {
                    "chat": ["BERAS", "HABIS!"],
                    "one": ["BELI", "SATU", "YA"],
                    "reply": ["GRUP RT", "..."],
                    "thanks": ["TERIMA", "KASIH!"],
                    "proof": ["BUKTI?"],
                    "photo": ["UNTUNG", "DAPAT!"],
                }[i],
            )
            tag(42, 10, "GRUP RT", M, 78)
        elif i == "salt":
            person(36, 45, G, L, "+", 1, True)
            desk()
            r(134, 31, 42, 39, W, INK)
            r(132, 26, 46, 7, C, INK)
            text(155, 50, "GARAM", D, 8, 39)
            line(55, 53, 103, 47 + bob, L, 4)
            o(104, 47 + bob, 10, 4, W, INK)
            top("SATU SENDOK TEH")
        elif i == "line":
            crowd(4)
            top("MASIH ADA?")
        else:
            rack(10 if i == "full" else max(0, 10 - int(u * 13)) if i == "loop" else 0)
            person(33, 46, C, INK, "!" if i != "wipe" else "", 1, False, True)
            if i == "wipe":
                r(73 + int(35 * (sin(t * 6) + 1)), 39, 28, 10, M, INK)
            top(
                {
                    "empty": "12.00 · HABIS",
                    "wipe": "CUMA DILAP",
                    "full": "PENUH LAGI",
                    "last": "BERAS HABIS?",
                    "loop": "TEOREMA THOMAS",
                }[i]
            )

    # Для повторной проверки рисуем ту же коробку. Оборотная сторона раскрывает деталь игрушки.
    def id_toys():
        def tick(x, y):
            o(x, y, 10, 10, G, INK)
            line(x - 6, y, x - 1, y + 5, INK, 3)
            line(x - 1, y + 5, x + 6, y - 5, INK, 3)

        def box(x, y, back=False):
            r(x - 27, y - 16, 55, 37, V, INK)
            r(x - 27, y + 12, 55, 9, B, INK)
            if back:
                r(x - 21, y - 12, 43, 21, W, INK)
                text(x, y - 3, "4027", M, 14)
            else:
                for j in range(8):
                    r(
                        x - 20 + j % 4 * 10,
                        y - 12 + j // 4 * 10,
                        11,
                        11,
                        [W, Y, C, P][(j + j // 4) % 4],
                        D,
                    )
                o(x - 10, y, 4, 4, G, INK)
                o(x + 11, y - 9, 4, 4, P, INK)

        if i in ("gift", "kid", "gift2", "unwrap", "which", "done"):
            person(37, 39, C, INK, "!" if i in ("which", "done") else "+", 1, True)
            person(159, 53, Y, INK, "+", -1, False, True)
            desk(70)
            box(97, 49 - bob)
            if i in ("gift", "gift2"):
                r(70, 33 - bob, 55, 30, P, INK)
                r(93, 33 - bob, 8, 37, Y)
                o(90, 31 - bob, 7, 4, Y, INK)
                o(104, 31 - bob, 7, 4, Y, INK)
            if i == "done":
                tick(87, 18)
                if u > 0.35:
                    tick(111, 18)
            else:
                tag(
                    108,
                    11,
                    {
                        "gift": "OM BIKIN APA?",
                        "kid": "PEMAIN?",
                        "gift2": "BUAT AKU?",
                        "which": "BAGIAN MANA?",
                        "unwrap": "BUATAN OM?",
                    }[i],
                )
        elif i in ("game", "open", "stop", "bottom", "shop"):
            person(46, 41, V, INK, "!" if i in ("stop", "shop") else "+", 1, True, True)
            desk()
            box(122, 44, i == "bottom" or (i == "shop" and u > 0.34))
            if i == "stop":
                o(122, 42, 18, 18, P, INK)
                r(110, 39, 25, 6, W)
            top(
                {
                    "game": "PABRIK MAINAN",
                    "open": "BOLEH LIHAT?",
                    "stop": "KHUSUS PEMASARAN",
                    "bottom": "BAWAH KOTAK",
                    "shop": "TOKO MAINAN",
                }[i]
            )
        elif i in ("boss", "two", "depts", "alien", "blank"):
            person(26, 43, C, INK, "!", 1, True, True)
            person(171, 42, P, INK, "", -1)
            desk()
            if i == "blank":
                tag(99, 40, "?", Y, 40, 16)
            else:
                for j in range(2):
                    page(64 + j * 38, 30)
                    tick(79 + j * 38, 47)
                if i == "boss":
                    line(102, 60, 131, 31, P, 4)
            top(
                {
                    "boss": "HAPUS SATU?",
                    "two": "KATA BOS?",
                    "depts": "DUA BAGIAN",
                    "alien": "ALIENASI KERJA",
                    "blank": "NGGAK TAHU",
                }[i]
            )
        else:
            for k in range(3):
                x = 7 + k * 63
                r(x, 15, 58, 53, INK)
                r(x + 2, 17, 54, 11, B)
                text(x + 29, 22, "TABEL " + str(k + 1), Y, 9)
                for j in range(1 + int(i in ("repeat", "same", "twice"))):
                    y = 38 + j * 19
                    if k < 2:
                        text(x + 29, y, "4027", W, 13)
                    elif j == 0 or (i == "twice" and h > 0.6):
                        tick(x + 29, y)
                    else:
                        text(x + 29, y, "?", P, 13)
            if i == "same":
                r(9, 65, 114, 2, Y)

    # При переходе от шести вариантов к шестидесяти меняем плотность сетки баннеров.
    def id_ads():
        def banner(x, y, k):
            r(x - 24, y - 15, 49, 30, [C, V, B, M][k], INK)
            if k == 1:
                o(x + 13, y - 7, 5, 5, W)
                o(x + 10, y - 9, 4, 4, V)
            else:
                o(x + 13, y - 7, 5, 5, Y)
            poly(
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
                    yy = y - 14 + (z * 13 + int(t * 30)) % 25
                    line(xx, yy, xx - 2, yy + 3, C)

        def lida(smile=False):
            person(37, 43, P, "#7d3133", "+" if smile else "!", 1, True)
            desk()
            laptop(41, 65)

        if i in ("leave", "one", "clock", "secret", "ten", "burn"):
            lida(i in ("one", "clock"))
            clock(99, 43, 16)
            if i == "one":
                robot(155, 39, M)
            elif i == "burn":
                for x in [68, 109, 150]:
                    poly(
                        [
                            (x, 80),
                            (x + 4, 59 + bob),
                            (x + 8, 66),
                            (x + 14, 51 - bob),
                            (x + 24, 80),
                        ],
                        P,
                    )
                    o(x + 11, 75, 6, 6, Y)
            else:
                person(164, 40, Y, INK, "+" if i == "ten" else "", -1, False, True)
            top(
                {
                    "leave": "LEMBUR LAGI?",
                    "one": "SISA 5 JAM",
                    "clock": "11.00 · SELESAI",
                    "secret": "JUJUR?",
                    "ten": "IDE BOS",
                    "burn": "LIDA",
                }[i]
            )
        elif i in ("city", "sun", "rain", "dry"):
            if i in ("city", "sun"):
                for z in range(3):
                    x = 37 + 62 * z
                    banner(x, 41, z if i == "sun" else 0)
                    tag(
                        x,
                        67,
                        (
                            ["JAKARTA", "SOLO", "BALI"]
                            if i == "city"
                            else ["PAGI", "MALAM", "HUJAN"]
                        )[z],
                        Y,
                        58,
                        9,
                    )
                top("VERSI BARU")
            else:
                banner(52, 42, 2)
                line(81, 42, 114, 42, W, 3)
                poly([(116, 42), (106, 35), (106, 49)], W)
                banner(145, 42, 3 if i == "dry" and h > 0.5 else 2)
                top("TANPA HUJAN?" if i == "dry" else "HUJAN")
        elif i in ("six", "sixty", "pick", "choose", "two", "oneout"):
            if i == "six":
                lida(True)
            else:
                robot(29, 42, M)
            if i in ("two", "oneout"):
                robot(170, 42, V)
            if i == "oneout":
                banner(98, 47, 0)
                top("1 PILIHAN")
            else:
                n = 6 if i == "six" else (6 + int(54 * h) if i == "sixty" else 60)
                for j in range(n):
                    x = 58 + j % 10 * 10
                    y = 24 + j // 10 * 9
                    r(x, y, 10, 8, [C, M, P, V][j % 4], INK)
                    r(x + 2, y + 4, 6, 2, Y)
                if i == "choose":
                    r(56 + int(9 * u) * 10, 31, 14, 12, None, Y)
                top(
                    {
                        "six": "6 × 10 MENIT",
                        "sixty": str(n) + " BANNER",
                        "pick": "DIPAKAI SEMUA?",
                        "choose": "PILIH SATU",
                        "two": "AI 1 + AI 2",
                    }[i]
                )
        elif i == "hours":
            sign("60 × 10 MENIT", "10 JAM", P)
            tag(127, 12, "+4 JAM", Y)
        elif i == "coal":
            for j in range(2):
                x = 49 + j * 98
                r(x - 39, 51, 76, 22, L, INK)
                for k in range(3 + j * 2):
                    r(x - 35 + k * 14, 34, 9, 18, B, INK)
                    o(x - 30 + k * 14, 28 + bob, 5, 5, W)
                for k in range(4 + int(9 * h) * j):
                    o(x - 32 + k % 7 * 10, 67 - k // 7 * 8, 5, 5, INK, D)
            top("PARADOKS JEVONS")

    # В галерее отдельно рисуем картину и отражение на стекле, чтобы показать смещение при движении.
    def id_gallery():
        def canvas(x, z=0):
            r(x - 29, 20, 59, 48, L, INK)
            r(x - 26, 23, 53, 42, B if z else V, Y)
            o(x + 12 - 22 * z, 34, 8, 8, M if z else Y)
            poly(
                [
                    (x - 25, 60),
                    (x - 6 + 9 * z, 29),
                    (x + 14, 56),
                    (x + 25, 40),
                    (x + 25, 63),
                    (x - 25, 63),
                ],
                C if z else D,
            )
            o(x - 12 + 24 * z, 49, 7, 7, P)
            line(x - 22, 43, x - 7, 26, W)
            line(x - 16, 41, x - 4, 27, W)

        def film(x):
            r(x - 28, 4, 57, 74, INK)
            r(x - 25, 8, 51, 65, B)
            o(x, 33, 14, 14, P, INK)
            poly([(x - 4, 25), (x + 9, 33), (x - 4, 41)], W)
            text(x, 59, "0:11", Y, 12)

        if i in ("phone", "letters", "left", "gone", "move", "glass", "wall", "book"):
            r(0, 0, 198, 82, "#593b58")
            r(0, 75, 198, 7, L)
            canvas(89)
            canvas(161, 1)
            x = 29 - (
                12 * h
                if i == "left"
                else 12
                if i == "gone"
                else 12 + 12 * h
                if i == "move"
                else 0
            )
            person(
                x,
                45,
                C if i in ("phone", "book") else V,
                INK,
                "!" if i in ("phone", "letters") else "+",
                1,
                False,
                True,
            )
            if i == "phone":
                r(47, 34, 12, 21, INK)
                r(49, 36, 8, 17, C)
            if i not in ("gone", "book"):
                dx = (
                    0
                    if i in ("phone", "letters")
                    else (36 * h if i == "left" else 36 + 36 * h if i == "move" else 72)
                )
                for xx in (89, 161):
                    label = Image.new("RGBA", (46, 17))
                    ImageDraw.Draw(label).text(
                        (23, 8),
                        "SENI",
                        font=ft(11),
                        anchor="mm",
                        fill=W,
                        stroke_width=1,
                        stroke_fill=INK,
                    )
                    label = label.transpose(Image.Transpose.ROTATE_180)
                    left = int(89 + dx - 23)
                    start = max(left, xx - 24)
                    end = min(left + 46, xx + 25)
                    if end > start:
                        crop = label.crop((start - left, 0, end - left, 17))
                        img.paste(crop, (start, 45), crop)
            if i == "wall":
                tag(89, 51, "SENI", Y)
            top(
                {
                    "phone": "KEBALIK?",
                    "letters": "ADA TULISAN",
                    "left": "GESER KIRI",
                    "gone": "HILANG",
                    "move": "PINDAH?",
                    "glass": "PANTULAN",
                    "wall": "PAPAN DI SEBERANG",
                    "book": "FOTO ARSIP",
                }[i]
            )
        elif i in ("source", "cost", "clock", "again", "three"):
            if i == "three":
                for k in range(1 + int(h * 2)):
                    film(36 + 63 * k)
            elif i == "again":
                person(43, 38, C, INK, "+", 1, False, True)
                film(140)
                tag(63, 69, "SUMBER SAYA", Y)
            else:
                film(37)
                clock(153, 34, 21)
                tag(153, 68, "2 JAM", P)
                text(93, 39, "VS", Y, 13)
                if i == "cost":
                    tag(99, 12, "HUKUM BRANDOLINI")
        elif i in ("links", "send", "answer", "who"):
            person(41, 40, V, INK, "!", 1)
            desk()
            stack(69, 65, 6)
            phone(
                143,
                38,
                ["ARSIP 1", "ARSIP 2", "ARSIP 3"]
                if i in ("links", "send")
                else ["SIAPA?"]
                if i == "who"
                else ["SUMBER?"],
            )
        else:
            person(49, 40, V, INK, "!" if i == "reply" else "", 1, False, True)
            desk()
            laptop(52, 65)
            phone(
                139,
                39,
                {
                    "ping": ["GRUP", "KELUARGA"],
                    "sorry": ["MAAF?"],
                    "reply": ["TAPI...", "KOK", "YAKIN?"],
                    "fair": ["KEBALIK", "ATAU", "NGGAK?"],
                }[i],
            )

    # Колокольчик отмечает мысли о белом медведе. По этим сигналам сравниваем группы.
    def id_bear():
        def bear(x, y):
            for j in (-15, 15):
                o(x + j, y - 13, 7, 7, W, INK)
                o(x + j, y - 13, 4, 4, L)
            o(x, y, 20, 18, W, INK)
            o(x, y + 7, 10, 8, "#f0daba", L)
            for j in (-8, 8):
                o(x + j, y - 4, 2, 2, INK)
            o(x, y + 3, 4, 3, INK)
            line(x, y + 5, x, y + 9, INK)
            line(x - 3, y + 9, x + 3, y + 9, INK)

        def bell(x, y):
            o(x, y - 4, 17, 13, Y, INK)
            r(x - 20, y, 41, 5, INK)
            r(x - 17, y + 1, 35, 2, L)
            r(x - 2, y - 21, 5, 5, W, INK)
            r(x - 5, y - 24, 11, 5, Y, INK)
            if i == "ding":
                for side in (-1, 1):
                    for a in (-1, 0, 1):
                        line(
                            x + side * 20,
                            y - 12 + a * 8,
                            x + side * (26 + flash * 4),
                            y - 12 + a * 12,
                            W,
                            2,
                        )

        if i in ("forget", "again", "check"):
            person(42, 42, V, INK, "!" if i == "check" else "", 1, True, True)
            desk()
            phone(
                135,
                40,
                [
                    "MANTAN",
                    "LUPA?" if i == "forget" else "CEK..." if i == "again" else "INGAT!",
                ],
            )
            if i == "check":
                for x in (129, 141):
                    o(x, 54, 6, 6, P)
                poly([(123, 55), (147, 55), (135, 65)], P, None)
        elif i in ("bell", "rule", "ding", "free", "open"):
            person(35, 42, V, INK, "!" if i in ("rule", "ding") else "+", 1, True, True)
            desk()
            bell(98, 61 + bob)
            if i == "bell":
                clock(156, 44, 17)
            else:
                bear(156, 43 + bob)
            if i == "rule":
                line(135, 60, 177, 25, P, 4)
            top(
                {
                    "bell": "5 MENIT",
                    "rule": "JANGAN DIPIKIRIN",
                    "ding": "TING!",
                    "free": "TERUS?",
                    "open": "SEKARANG BOLEH",
                }[i]
            )
        elif i in ("compare", "groups", "more"):
            r(98, 0, 2, 82, INK)
            tag(49, 11, "BOLEH", M, 90)
            tag(149, 11, "TADI DILARANG", P, 94)
            bear(49, 48)
            if i == "compare":
                text(149, 48, "?", Y, 24)
            else:
                bear(149, 44)
                if u > 0.2:
                    bear(126, 60)
                if u > 0.45:
                    bear(173, 60)
        elif i in ("bear", "why", "loop"):
            person(41, 43, V, INK, "!", 1, True, True)
            desk()
            o(73, 39, 4, 4, W)
            o(88, 30, 6, 6, W)
            o(136, 47, 39, 29, W)
            bear(136, 48 + bob)
            if i == "why":
                text(172, 39, "?", Y, 18)
            top("EFEK PANTULAN" if i == "loop" else "BERUANG KUTUB")
        else:
            person(41, 43, B, INK, "!" if i == "final" else "", 1, True, True)
            r(24, 20, 35, 10, C, INK)
            r(39, 28, 26, 4, B, INK)
            o(43, 25, 3, 3, Y, INK)
            r(72, 43, 13, 40, Y, INK)
            if i in ("end", "none", "final"):
                person(169, 42, Y, INK, "+", -1, False, True)
            elif i == "gate":
                person(172 - 38 * h, 42, P, INK, "+", -1)
            r(76, 60, 121, 8, W, INK)
            for k in range(6):
                r(81 + k * 20, 61, 10, 6, P)
            if i == "final":
                o(68, 24, 4, 4, W)
                o(81, 16, 6, 6, W)
                bear(113, 23 + bob)
            else:
                tag(
                    119,
                    11,
                    {
                        "guard": "SATPAM",
                        "gate": "BERUANG?",
                        "end": "ADA YANG MASUK?",
                        "none": "NGGAK, PAK",
                    }[i],
                )

    # На кухне фиксируем положение сковороды, чтобы было видно, что меняется при готовке.
    def ru_kitchen():
        def pan(x, y):
            r(x + 20, y - 5, 40, 8, INK)
            o(x, y, 30, 14, INK, W)
            o(x, y - 1, 25, 10, B, INK)
            if i == "scratch":
                line(x - 11, y + 4, x + 9, y - 7, W, 2)
            if i == "burn":
                o(x, y, 14, 8, L, INK)
                o(x, y, 11, 6, INK)

        if i in ("bowl", "spoon"):
            person(37, 42, C, INK, "!", 1, True)
            desk()
            o(124, 58, 33, 16, M, INK)
            o(124, 51, 33, 10, W, INK)
            o(139, 51, 7, 6, Y)
            x = 100 + int(38 * h)
            line(x, 37, x + 37, 22, W, 4)
            o(x, 36, 9, 4, W, INK)
            top("МУКА • 1 ИЛИ 2?" if i == "spoon" else "ТВОРОГ + ЯЙЦО")
        elif i in ("scratch", "pan", "save", "burn"):
            person(36, 41, C, INK, "!", 1, True, True)
            desk()
            pan(115, 55 + bob)
            top(
                {
                    "scratch": "НА ВЫБРОС?",
                    "burn": "ВСЁ ПРИЛИПЛО",
                    "pan": "СКОВОРОДКА",
                    "save": "КАК СПАСТИ",
                }[i]
            )
        elif i == "pizza":
            person(45, 42, P, INK, "+", 1, True)
            desk()
            r(90, 26, 92, 50, L, INK)
            o(136, 51, 36, 22, Y, INK)
            for k in range(7):
                o(136 + int(23 * sin(k * 1.8)), 51 + int(14 * sin(k * 3.7)), 4, 4, P, INK)
            top("ЗАВТРАК ДОСТАВЛЕН")
        elif i == "clock":
            clock(50, 45, 26)
            text(139, 49, "ВРЕМЯ", Y, 16)
        else:
            person(41, 44, C, INK, "!", 1, True, True)
            desk()
            words = {
                "phone": ["ОДНА", "МИНУТА"],
                "doctor": ["2 ТАЙНЫ", "ВРАЧЕЙ"],
                "recipe": ["СЫРНИКИ", "ЗА 1 МИН"],
                "scroll": ["ЧИТАЙ", "НИЖЕ", "↓"],
                "feed": ["ЕЩЁ", "ОДИН", "РОЛИК"],
            }[i]
            phone(133, 46, words)
            r(107, 64, int(1 + h * 50), 3, P)

    # В индонезийской версии заменяем ингредиенты, сохраняя последовательность действий.
    def id_kitchen():
        def pan(x, y):
            r(x + 20, y - 5, 40, 8, INK)
            o(x, y, 30, 14, INK, W)
            o(x, y - 1, 25, 10, B, INK)
            if i == "scratch":
                line(x - 11, y + 4, x + 9, y - 7, W, 2)
            if i == "burn":
                o(x, y, 14, 8, L, INK)
                o(x, y, 11, 6, INK)

        if i in ("bowl", "spoon"):
            person(37, 42, C, INK, "!", 1, True)
            desk()
            o(124, 58, 33, 16, M, INK)
            o(124, 51, 33, 10, W, INK)
            o(139, 51, 7, 6, Y)
            x = 100 + int(38 * h)
            line(x, 37, x + 37, 22, W, 4)
            o(x, 36, 9, 4, W, INK)
            top("TEPUNG • 1 ATAU 2?" if i == "spoon" else "PISANG + TELUR")
        elif i in ("scratch", "pan", "save", "burn"):
            person(36, 41, C, INK, "!", 1, True, True)
            desk()
            pan(115, 55 + bob)
            top(
                {
                    "scratch": "BUANG AJA?",
                    "burn": "LENGKET!",
                    "pan": "WAJAN",
                    "save": "CARA MEMPERBAIKI",
                }[i]
            )
        elif i == "pizza":
            person(45, 42, P, INK, "+", 1, True)
            desk()
            r(90, 26, 92, 50, L, INK)
            o(136, 51, 36, 22, Y, INK)
            for k in range(7):
                o(136 + int(23 * sin(k * 1.8)), 51 + int(14 * sin(k * 3.7)), 4, 4, P, INK)
            top("SARAPAN TIBA")
        elif i == "clock":
            clock(50, 45, 26)
            text(139, 49, "WAKTU", Y, 16)
        else:
            person(41, 44, C, INK, "!", 1, True, True)
            desk()
            words = {
                "phone": ["SATU", "MENIT"],
                "doctor": ["2 RAHASIA", "DOKTER"],
                "recipe": ["PANCAKE", "1 MENIT"],
                "scroll": ["BACA", "DI BAWAH", "↓"],
                "feed": ["SATU", "VIDEO", "LAGI"],
            }[i]
            phone(133, 46, words)
            r(107, 64, int(1 + h * 50), 3, P)

    # Кухонные и общие сцены имеют короткие имена. Для остальных разбираем строку «группа/действие».
    if i in KITCHEN:
        (ru_kitchen if lang == "ru" else id_kitchen)()
    elif "/" in i:
        group, i = i.split("/", 1)
        # После разделения в i остаётся локальное действие. Язык выбирает реализацию всей группы.
        painters = {
            "ru_pool": ru_pool,
            "id_pool": id_pool,
            "ru_taxi": ru_taxi,
            "id_taxi": id_taxi,
            "ru_radio": ru_radio,
            "id_radio": id_radio,
            "ru_parking": ru_parking,
            "id_parking": id_parking,
            "ru_books": ru_books,
            "id_books": id_books,
            "ru_bus": ru_bus,
            "id_bus": id_bus,
            "id_interview": id_interview,
            "id_rice": id_rice,
            "id_toys": id_toys,
            "id_ads": id_ads,
            "id_gallery": id_gallery,
            "id_bear": id_bear,
        }
        painters[lang + "_" + group]()
    elif i == "office":
        person(45, 43, C, INK, "!", 1, True, True)
        desk()
        laptop(69, 65)
        stack(140, 65, 2 + int(h * 6))
        top(label)
    elif i == "crowd":
        crowd(2 + int(h * 3))
        top(label)
    elif i == "time":
        clock(45, 45, 23)
        person(142, 43, V, INK, "!", -1, True)
        desk(73)
        top(label)
    elif i == "robot":
        person(45, 43, C, INK, "!", 1, True, True)
        robot(133, 41, M)
        desk()
        top(label)
    elif i == "traffic":
        r(0, 59, 198, 23, INK)
        car(12 + int(u * 158), 58, Y, True)
        top(label)
    elif i == "paper":
        person(50, 42, M, INK, "!", 1, True)
        desk()
        page(110, 25, 52, 40)
        top(label)
    elif i == "news":
        sign(label, "?!" if h > 0.55 else "...")
    else:
        raise ValueError("Unknown scene " + i)
    return img


KITCHEN = {
    "pan",
    "burn",
    "save",
    "scratch",
    "pizza",
    "clock",
    "phone",
    "scroll",
    "doctor",
    "feed",
    "spoon",
    "bowl",
    "recipe",
}
GENERIC = {"office", "crowd", "time", "robot", "traffic", "paper", "news"}

# Для новой группы регистрируем здесь допустимые действия и выше добавляем функцию рисования.
PRESETS = {
    "ru_pool": [
        "bucket",
        "clean",
        "clock",
        "crop",
        "feed",
        "hotel",
        "pay",
        "phone",
        "pool",
        "post",
        "shift",
        "sun",
    ],
    "id_pool": [
        "bucket",
        "clean",
        "clock",
        "crop",
        "feed",
        "hotel",
        "pay",
        "phone",
        "pool",
        "post",
        "shift",
        "sun",
    ],
    "ru_taxi": [
        "calendar",
        "coffee",
        "compare",
        "cow",
        "eta",
        "home",
        "late",
        "lift",
        "old",
        "street",
        "taxi",
        "timer",
        "train",
        "window",
    ],
    "id_taxi": [
        "calendar",
        "coffee",
        "compare",
        "cow",
        "eta",
        "home",
        "late",
        "lift",
        "old",
        "street",
        "taxi",
        "timer",
        "train",
        "window",
    ],
    "ru_radio": [
        "crowd",
        "dj",
        "download",
        "history",
        "interview",
        "loop",
        "mic",
        "radio",
        "retry",
        "sing",
        "stage",
        "three",
        "tracks",
    ],
    "id_radio": [
        "crowd",
        "dj",
        "download",
        "history",
        "interview",
        "loop",
        "mic",
        "radio",
        "retry",
        "sing",
        "stage",
        "three",
        "tracks",
    ],
    "ru_parking": [
        "chat",
        "full",
        "guest",
        "key",
        "last",
        "paid",
        "price",
        "swap",
        "wait",
    ],
    "id_parking": [
        "chat",
        "full",
        "guest",
        "key",
        "last",
        "paid",
        "price",
        "swap",
        "wait",
    ],
    "ru_books": [
        "author",
        "book",
        "chair",
        "clap",
        "cup",
        "group",
        "mic",
        "missing",
        "pocket",
        "tea",
        "throw",
        "whisper",
    ],
    "id_books": [
        "author",
        "book",
        "chair",
        "clap",
        "cup",
        "group",
        "mic",
        "missing",
        "pocket",
        "tea",
        "throw",
        "whisper",
    ],
    "ru_bus": [
        "bus",
        "date",
        "desk",
        "door",
        "group",
        "hall",
        "mic",
        "route",
        "shift",
        "shop",
        "sleep",
        "stop",
        "watch",
    ],
    "id_bus": [
        "bus",
        "date",
        "desk",
        "door",
        "group",
        "hall",
        "mic",
        "route",
        "shift",
        "shop",
        "sleep",
        "stop",
        "watch",
    ],
    "id_interview": [
        "boss",
        "both",
        "face",
        "five",
        "halo",
        "hired",
        "late",
        "lateagain",
        "minus",
        "monday",
        "other",
        "pass",
        "reveal",
        "score",
        "sorry",
        "suit",
        "sweater",
        "test",
        "think",
        "why",
    ],
    "id_rice": [
        "cart",
        "chat",
        "empty",
        "four",
        "full",
        "last",
        "line",
        "look",
        "loop",
        "neighbor",
        "one",
        "photo",
        "proof",
        "reply",
        "salt",
        "six",
        "thanks",
        "wife",
        "wipe",
    ],
    "id_toys": [
        "alien",
        "blank",
        "boss",
        "bottom",
        "code",
        "depts",
        "done",
        "game",
        "gift",
        "gift2",
        "kid",
        "open",
        "repeat",
        "same",
        "shop",
        "stop",
        "twice",
        "two",
        "unwrap",
        "which",
    ],
    "id_ads": [
        "burn",
        "choose",
        "city",
        "clock",
        "coal",
        "dry",
        "hours",
        "leave",
        "one",
        "oneout",
        "pick",
        "rain",
        "secret",
        "six",
        "sixty",
        "sun",
        "ten",
        "two",
    ],
    "id_gallery": [
        "again",
        "answer",
        "book",
        "clock",
        "cost",
        "fair",
        "glass",
        "gone",
        "left",
        "letters",
        "links",
        "move",
        "phone",
        "ping",
        "reply",
        "send",
        "sorry",
        "source",
        "three",
        "wall",
        "who",
    ],
    "id_bear": [
        "again",
        "bear",
        "bell",
        "check",
        "compare",
        "ding",
        "end",
        "final",
        "forget",
        "free",
        "gate",
        "groups",
        "guard",
        "loop",
        "more",
        "none",
        "open",
        "rule",
        "why",
    ],
}


# Проверка сценария получает только те сцены, которые можно нарисовать на выбранном языке.
def options(language):
    return (
        KITCHEN
        | GENERIC
        | {
            key.split("_", 1)[1] + "/" + cue
            for key, values in PRESETS.items()
            if key.startswith(language + "_")
            for cue in values
        }
    )
