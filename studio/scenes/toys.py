"""Двойная проверка игрушки."""

from .primitives import INK, B, C, Canvas, D, G, M, P, V, W, Y


# Для повторной проверки рисуем ту же коробку. Оборотная сторона раскрывает деталь игрушки.
def draw(p: Canvas) -> None:
    def tick(x, y):
        p.ellipse(x, y, 10, 10, G, INK)
        p.line(x - 6, y, x - 1, y + 5, INK, 3)
        p.line(x - 1, y + 5, x + 6, y - 5, INK, 3)

    def box(x, y, back=False):
        p.rect(x - 27, y - 16, 55, 37, V, INK)
        p.rect(x - 27, y + 12, 55, 9, B, INK)
        if back:
            p.rect(x - 21, y - 12, 43, 21, W, INK)
            p.text(x, y - 3, "4027", M, 14)
        else:
            for j in range(8):
                p.rect(
                    x - 20 + j % 4 * 10,
                    y - 12 + j // 4 * 10,
                    11,
                    11,
                    [W, Y, C, P][(j + j // 4) % 4],
                    D,
                )
            p.ellipse(x - 10, y, 4, 4, G, INK)
            p.ellipse(x + 11, y - 9, 4, 4, P, INK)

    if p.cue in ("gift", "kid", "gift2", "unwrap", "which", "done"):
        p.person(37, 39, C, INK, "!" if p.cue in ("which", "done") else "+", 1, True)
        p.person(159, 53, Y, INK, "+", -1, False, True)
        p.desk(70)
        box(97, 49 - p.bob)
        if p.cue in ("gift", "gift2"):
            p.rect(70, 33 - p.bob, 55, 30, P, INK)
            p.rect(93, 33 - p.bob, 8, 37, Y)
            p.ellipse(90, 31 - p.bob, 7, 4, Y, INK)
            p.ellipse(104, 31 - p.bob, 7, 4, Y, INK)
        if p.cue == "done":
            tick(87, 18)
            if p.u > 0.35:
                tick(111, 18)
        else:
            p.tag(
                108,
                11,
                {
                    "gift": "OM BIKIN APA?",
                    "kid": "PEMAIN?",
                    "gift2": "BUAT AKU?",
                    "which": "BAGIAN MANA?",
                    "unwrap": "BUATAN OM?",
                }[p.cue],
            )
    elif p.cue in ("game", "open", "stop", "bottom", "shop"):
        p.person(46, 41, V, INK, "!" if p.cue in ("stop", "shop") else "+", 1, True, True)
        p.desk()
        box(122, 44, p.cue == "bottom" or (p.cue == "shop" and p.u > 0.34))
        if p.cue == "stop":
            p.ellipse(122, 42, 18, 18, P, INK)
            p.rect(110, 39, 25, 6, W)
        p.top(
            {
                "game": "PABRIK MAINAN",
                "open": "BOLEH LIHAT?",
                "stop": "KHUSUS PEMASARAN",
                "bottom": "BAWAH KOTAK",
                "shop": "TOKO MAINAN",
            }[p.cue]
        )
    elif p.cue in ("boss", "two", "depts", "alien", "blank"):
        p.person(26, 43, C, INK, "!", 1, True, True)
        p.person(171, 42, P, INK, "", -1)
        p.desk()
        if p.cue == "blank":
            p.tag(99, 40, "?", Y, 40, 16)
        else:
            for j in range(2):
                p.page(64 + j * 38, 30)
                tick(79 + j * 38, 47)
            if p.cue == "boss":
                p.line(102, 60, 131, 31, P, 4)
        p.top(
            {
                "boss": "HAPUS SATU?",
                "two": "KATA BOS?",
                "depts": "DUA BAGIAN",
                "alien": "ALIENASI KERJA",
                "blank": "NGGAK TAHU",
            }[p.cue]
        )
    else:
        for k in range(3):
            x = 7 + k * 63
            p.rect(x, 15, 58, 53, INK)
            p.rect(x + 2, 17, 54, 11, B)
            p.text(x + 29, 22, "TABEL " + str(k + 1), Y, 9)
            for j in range(1 + int(p.cue in ("repeat", "same", "twice"))):
                y = 38 + j * 19
                if k < 2:
                    p.text(x + 29, y, "4027", W, 13)
                elif j == 0 or (p.cue == "twice" and p.h > 0.6):
                    tick(x + 29, y)
                else:
                    p.text(x + 29, y, "?", P, 13)
        if p.cue == "same":
            p.rect(9, 65, 114, 2, Y)
