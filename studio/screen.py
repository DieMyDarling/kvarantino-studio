"""Rasterize the story monitor on the same clock as the dialogue."""

import subprocess
from bisect import bisect_right

from PIL import Image, ImageDraw

from .alignment import font
from .scenes import frame


def monitor(ep, tm, folder):
    cover = Image.new("RGB", (792, 328), "#110f29")
    pen = ImageDraw.Draw(cover)
    for y in range(0, 328, 5):
        pen.line((0, y, 792, y), "#1e1936")
    for x in range(12, 740, 32):
        for y in (14, 308):
            pen.rectangle((x, y, x + 18, y + 5), fill="#4a3e6e")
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
    starts = [round(t["start"] * 15) for t in tm["turns"].values()] + [tm["total"]]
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
            "15",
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
            j = bisect_right(starts, n) - 1
            row = ep["turns"][j]
            elapsed = (n - starts[j]) / (starts[j + 1] - starts[j])
            pic = frame(ep["language"], row["scene"], n / 15, elapsed, row.get("label", ""))
            proc.stdin.write(pic.tobytes())
    if proc.returncode:
        raise RuntimeError("TV encode failed")
