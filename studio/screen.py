"""Обложка и пиксельные сценки на мониторе студии в ритме диалога."""

import subprocess
from bisect import bisect_right

from PIL import Image, ImageDraw

from .alignment import font
from .scenes import frame
from .timing import FPS, tick_at


def monitor(ep, tm, folder):
    # Обложку рисуем сразу в выходном размере. Так у букв остаются гладкие края
    # даже рядом с увеличенной вчетверо пиксельной графикой.
    cover = Image.new("RGB", (792, 328), "#110f29")
    pen = ImageDraw.Draw(cover)
    for y in range(0, 328, 5):
        pen.line((0, y, 792, y), "#1e1936")
    for x in range(12, 740, 32):
        for y in (14, 308):
            pen.rectangle((x, y, x + 18, y + 5), fill="#4a3e6e")
    # Центрируем видимый прямоугольник букв с учётом смещения относительно начала строки.
    for text, y, color in zip(ep["cover"], [104, 220], ["#fff3d6", "#ffcb54"], strict=False):
        f = next(font(z) for z in range(92, 33, -1) if font(z).getlength(text) < 750)
        box = pen.textbbox((0, 0), text, font=f)
        pen.text(
            ((792 - box[2] - box[0]) // 2, y - (box[3] + box[1]) // 2),
            text,
            font=f,
            fill=color,
            stroke_width=2,
            stroke_fill="#150c2c",
        )
    cover.save(folder / "cover.png")
    # Последняя граница замыкает последнюю сцену. Пауза перед ответом
    # принадлежит предыдущему плану.
    starts = [tick_at(t["start"]) for t in tm["turns"].values()] + [tm["total"]]
    # Временный поток RGB кодируем без потерь, чтобы не размыть мелкие детали монитора.
    with subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "198x82",
            "-r",
            str(FPS),
            "-i",
            "pipe:0",
            "-c:v",
            "libx264rgb",
            "-crf",
            "0",
            "-preset",
            "ultrafast",
            folder / "tv.mp4",
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        for n in range(tm["total"]):
            # На самой границе bisect_right выбирает уже новую реплику.
            # Движение внутри неё проходит от 0 до 1 за фактическую длину плана.
            j = bisect_right(starts, n) - 1
            row = ep["turns"][j]
            elapsed = (n - starts[j]) / (starts[j + 1] - starts[j])
            pic = frame(ep["language"], row["scene"], n / FPS, elapsed, row.get("label", ""))
            proc.stdin.write(pic.tobytes())
    if proc.returncode:
        raise RuntimeError("TV encode failed")
