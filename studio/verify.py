"""Проверка готового MP4 по декодированному звуку, кадрам и монтажной разметке."""

import hashlib
import io
import itertools
import json
import subprocess

import numpy as np
from PIL import Image

from .common import ROOT, load, save
from .story import require


# Приводим эталон и звук из MP4 к одному каналу и частоте 12 кГц для сравнения.
def mono(path):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                path,
                "-vn",
                "-ar",
                "12000",
                "-ac",
                "1",
                "-f",
                "s16le",
                "pipe:1",
            ]
        ),
        "<i2",
    ).astype(float)


def stamp(t):
    # Сначала округляем полное время в миллисекундах. Тогда переносы через
    # границы секунд и минут не дадут некорректную метку SRT.
    seconds, ms = divmod(round(1000 * t / 15), 1000)
    minutes, s = divmod(seconds, 60)
    return f"{minutes // 60:02}:{minutes % 60:02}:{s:02},{ms:03}"


def verify(key):
    folder = ROOT / "out" / key
    work = ROOT / ".work" / key
    ep = load(work / "episode.json")
    tm = load(work / "takes.json")
    length = tm["total"]
    movie = folder / (key + ".mp4")
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", movie]
        )
    )
    video, audio = meta["streams"][:2]
    duration = float(video["duration"])
    # В секунде 15 тактов анимации и 30 выходных кадров. Длина отбивки
    # задана в тактах и зависит от состава ведущих.
    n = length * 2
    end = (90 if ep["solo"] else 87) if ep["outro"] else 0
    require(
        (
            video["width"],
            video["height"],
            int(video["nb_frames"]),
            video["r_frame_rate"],
            video["codec_name"],
            audio["codec_name"],
        )
        == (1080, 1920, n + end * 2, "30/1", "h264", "aac"),
        "Unexpected stream settings or frame count",
    )
    require(abs(float(audio["duration"]) - duration) < 0.05, "Stream drift")
    decoded = mono(movie)

    # Сравниваем форму сигнала на общей длине. Сжатие AAC меняет значения
    # отдельных отсчётов, но при сдвиге речи падает корреляция.
    def correlate(a, b):
        count = min(len(a), len(b))
        q = float(np.corrcoef(a[:count], b[:count])[0, 1])
        require(q > 0.96, f"Audio correlation {q:.3f}")
        return round(q, 4)

    # При 12 кГц на один выходной кадр приходится 400 отсчётов.
    speech = correlate(decoded[: n * 400], mono(work / "master.wav"))
    cues = load(folder / "animation.json")["subtitles"]
    require(cues[0][0] == 0 and cues[-1][1] == length, "Missing speech coverage")
    # Допуск 35 мс покрывает округление начала реплики до ближайшего такта анимации.
    for turn in tm["turns"].values():
        require(
            any(
                row[2] == turn["speaker"] and abs(row[0] / 15 - turn["start"]) < 0.035
                for row in cues
            ),
            "Speaker cue drift",
        )
    outro = None
    if end:
        source = ROOT / "assets/endings" / ep["ending"]
        # Пропускаем первые 800 отсчётов у стыка и сравниваем отбивку отдельно,
        # чтобы длинная основная дорожка не скрыла ошибку в конце.
        outro = correlate(
            decoded[n * 400 + 800 : n * 400 + 68000],
            mono(source.with_suffix(".mp4"))[800:68000],
        )
        # Субтитры отбивки начинаются с нуля в её собственном файле.
        cues += [
            [a + length, b + length, *row] for a, b, *row in load(source.with_suffix(".json"))
        ]
    require(
        all(0 <= r[0] < r[1] <= length + end for r in cues)
        and all(a[1] <= b[0] for a, b in itertools.pairwise(cues)),
        "Check SRT order",
    )
    srt = "\n\n".join(
        f"{i}\n{stamp(a)} --> {stamp(b)}\n" + "\n".join(lines)
        for i, (a, b, _, _, *lines) in enumerate(cues, 1)
    )
    (folder / (key + ".srt")).write_text(srt + "\n", "utf8")
    cover = np.asarray(Image.open(work / "cover.png"), float)
    # Кадры 0 и 8 ещё содержат обложку. С кадра 9 уже видна первая сценка.
    sample = [0, 8, 9, n // 2, n - 3] + ([n + 41] if end else [])
    sheet = Image.new("RGB", (216 * len(sample), 384))
    diffs = []
    for j, k in enumerate(sample):
        data = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                str(k / 30),
                "-i",
                movie,
                "-frames:v",
                "1",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "pipe:1",
            ]
        )
        pic = Image.open(io.BytesIO(data)).convert("RGB")
        # Сравниваем только область монитора. Ведущие могут двигаться с первого кадра.
        diffs.append(
            round(
                float(np.abs(np.array(pic.crop((144, 370, 936, 698)), float) - cover).mean()),
                1,
            )
        )
        sheet.paste(pic.resize((216, 384)), (216 * j, 0))
    sheet.save(folder / "check.jpg", quality=93)
    require(max(diffs[:2]) < 12 and diffs[2] > 16, "Check cover transition at frame 9")
    # Записываем контрольную сумму именно того файла, который прошёл все проверки.
    report = {
        "title": ep["title"],
        "duration": duration,
        "frames": n + end * 2,
        "language": ep["language"],
        "sha256": hashlib.sha256(movie.read_bytes()).hexdigest(),
        "captions": len(cues),
        "speech": speech,
        "outro": outro,
        "coverError": diffs[:3],
    }
    save(folder / "verified.json", report)
    print(movie.relative_to(ROOT), report)
