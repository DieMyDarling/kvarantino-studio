"""Отражение в галерее."""

from PIL import Image, ImageDraw

from .primitives import INK, B, C, Canvas, D, L, M, P, V, W, Y, ft


# В галерее отдельно рисуем картину и отражение на стекле, чтобы показать смещение при движении.
def draw(p: Canvas) -> None:
    def canvas(x, z=0):
        p.rect(x - 29, 20, 59, 48, L, INK)
        p.rect(x - 26, 23, 53, 42, B if z else V, Y)
        p.ellipse(x + 12 - 22 * z, 34, 8, 8, M if z else Y)
        p.poly(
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
        p.ellipse(x - 12 + 24 * z, 49, 7, 7, P)
        p.line(x - 22, 43, x - 7, 26, W)
        p.line(x - 16, 41, x - 4, 27, W)

    def film(x):
        p.rect(x - 28, 4, 57, 74, INK)
        p.rect(x - 25, 8, 51, 65, B)
        p.ellipse(x, 33, 14, 14, P, INK)
        p.poly([(x - 4, 25), (x + 9, 33), (x - 4, 41)], W)
        p.text(x, 59, "0:11", Y, 12)

    if p.cue in ("phone", "letters", "left", "gone", "move", "glass", "wall", "book"):
        p.rect(0, 0, 198, 82, "#593b58")
        p.rect(0, 75, 198, 7, L)
        canvas(89)
        canvas(161, 1)
        x = 29 - (
            12 * p.h
            if p.cue == "left"
            else 12
            if p.cue == "gone"
            else 12 + 12 * p.h
            if p.cue == "move"
            else 0
        )
        p.person(
            x,
            45,
            C if p.cue in ("phone", "book") else V,
            INK,
            "!" if p.cue in ("phone", "letters") else "+",
            1,
            False,
            True,
        )
        if p.cue == "phone":
            p.rect(47, 34, 12, 21, INK)
            p.rect(49, 36, 8, 17, C)
        if p.cue not in ("gone", "book"):
            dx = (
                0
                if p.cue in ("phone", "letters")
                else (36 * p.h if p.cue == "left" else 36 + 36 * p.h if p.cue == "move" else 72)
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
                    p.image.paste(crop, (start, 45), crop)
        if p.cue == "wall":
            p.tag(89, 51, "SENI", Y)
        p.top(
            {
                "phone": "KEBALIK?",
                "letters": "ADA TULISAN",
                "left": "GESER KIRI",
                "gone": "HILANG",
                "move": "PINDAH?",
                "glass": "PANTULAN",
                "wall": "PAPAN DI SEBERANG",
                "book": "FOTO ARSIP",
            }[p.cue]
        )
    elif p.cue in ("source", "cost", "clock", "again", "three"):
        if p.cue == "three":
            for k in range(1 + int(p.h * 2)):
                film(36 + 63 * k)
        elif p.cue == "again":
            p.person(43, 38, C, INK, "+", 1, False, True)
            film(140)
            p.tag(63, 69, "SUMBER SAYA", Y)
        else:
            film(37)
            p.clock(153, 34, 21)
            p.tag(153, 68, "2 JAM", P)
            p.text(93, 39, "VS", Y, 13)
            if p.cue == "cost":
                p.tag(99, 12, "HUKUM BRANDOLINI")
    elif p.cue in ("links", "send", "answer", "who"):
        p.person(41, 40, V, INK, "!", 1)
        p.desk()
        p.stack(69, 65, 6)
        p.phone(
            143,
            38,
            ["ARSIP 1", "ARSIP 2", "ARSIP 3"]
            if p.cue in ("links", "send")
            else ["SIAPA?"]
            if p.cue == "who"
            else ["SUMBER?"],
        )
    else:
        p.person(49, 40, V, INK, "!" if p.cue == "reply" else "", 1, False, True)
        p.desk()
        p.laptop(52, 65)
        p.phone(
            139,
            39,
            {
                "ping": ["GRUP", "KELUARGA"],
                "sorry": ["MAAF?"],
                "reply": ["TAPI...", "KOK", "YAKIN?"],
                "fair": ["KEBALIK", "ATAU", "NGGAK?"],
            }[p.cue],
        )
