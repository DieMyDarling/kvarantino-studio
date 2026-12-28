"""Обработка голосов, сведение студийной дорожки и расчёт времени реплик для анимации."""

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

cfg = json.loads(Path("format.json").read_text(encoding="utf-8"))
audio = cfg["audio"]
hz = audio["sampleRate"]
fps = cfg["logicalFps"]
tick, remainder = divmod(hz, fps)
if remainder:
    raise ValueError("Non-integral audio tick")
src = Path(".work") / sys.argv[1]
cache = Path(".work") / sys.argv[1]
cache.mkdir(exist_ok=True, parents=True)
ep = json.loads((src / "episode.json").read_text(encoding="utf-8"))


# Передаём в FFmpeg и обратно массивы float32 без промежуточных файлов.
def ff(data, filters):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(hz),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-af",
            filters,
            "-ar",
            str(hz),
            "-ac",
            "1",
            "-f",
            "f32le",
            "pipe:1",
        ],
        input=data.astype("<f4").tobytes(),
    )


def process(x, filt):
    return np.frombuffer(ff(x, filt), dtype="<f4").astype(float)


# Перед записью в PCM16 ограничиваем амплитуду, чтобы избежать переполнения.
def save(path, data):
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, hz, 0, "NONE", "not compressed"))
        w.writeframes(np.rint(np.clip(data, -1, 1) * 32766).astype("<i2").tobytes())


# Ведём позицию в отсчётах одного канала. Округление каждой реплики до кадра накопило бы ошибку.
timing = {}
cursor = 0
tracks = []
cuts = [
    (str(i + 1), row.get("gap", 0.26 if i else 0.1), row.get("speed", 1))
    for i, row in enumerate(ep["turns"])
]
for i, (tag, gap, speed) in enumerate(cuts, 1):
    frog = ep["turns"][i - 1]["speaker"] == "f"
    actor = audio["frog" if frog else "alex"]
    assert 0 <= gap <= 15 and 0.5 <= speed <= 2
    with wave.open(str(src / "audio" / (tag + ".wav")), "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (
            audio["sourceRate"],
            1,
            2,
        ), "Expected mono 24kHz PCM16"
        data = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    x = data
    assert len(x) >= 960 and np.max(np.abs(x)) > 0.0001, "Empty take " + tag
    # Оставляем фильтрам 40 мс тишины для обработки последнего звука.
    x = np.r_[x, np.zeros(960)]
    # Смена частоты меняет и тон, и темп. Компенсируем её вклад в темп через atempo.
    rate = round(audio["sourceRate"] * 2 ** (actor["semitones"] / 12))
    fx = f"asetrate={rate},aresample=24000," if rate != 24000 else ""
    if rate != 24000 or speed != 1:
        fx += f"atempo={speed * (24000 / rate):.8f},"
    fx += f"aresample={hz}," + audio["speechFilter"]
    b = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            "24000",
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-af",
            fx,
            "-ar",
            str(hz),
            "-ac",
            "1",
            "-f",
            "f32le",
            "pipe:1",
        ],
        input=x.astype("<f4").tobytes(),
    )
    v = np.frombuffer(b, dtype="<f4").astype(float)
    if len(v) < 960 or not np.any(v):
        raise ValueError("Empty processed take " + tag)
    # Короткие плавные переходы на границах убирают щелчки при монтаже.
    v[:120] *= np.linspace(0, 1, 120)
    v[-384:] *= np.linspace(1, 0, 384)
    # Сравниваем громкость актёров по активным окнам длиной 20 мс, исключая тихие паузы.
    rms = np.sqrt(np.mean(np.square(v[: len(v) // 960 * 960].reshape(-1, 960)), axis=1))
    v *= 10 ** (actor["rmsDb"] / 20) / np.sqrt(np.mean(np.square(rms[rms > max(rms) * 0.080])))
    # Начало следующей реплики зависит от реальной длины звука после фильтров.
    onset = cursor + round(gap * hz)
    cursor = onset + len(v)

    tracks.append((onset, cursor, v, actor["pan"]))
    timing[i] = {
        "start": round(onset / hz, 5),
        "end": round(cursor / hz, 5),
        "speaker": "f" if frog else "a",
        "speed": speed,
    }
    print(i, round(onset / hz, 2), round(cursor / hz, 2), round(np.max(abs(v)), 2), flush=True)
# При 48 кГц на один шаг анимации (1/15 секунды) приходится 3200 отсчётов.
# Округляем вверх, чтобы поместился весь хвост записи.
total = int(np.ceil((cursor + audio["tailSeconds"] * hz) / tick))

dry = np.zeros((total * tick, 2))
for start, end, voice, pan in tracks:
    dry[start:end] += voice[:, None] * np.array(pan)
noise = np.zeros_like(dry)
# Для мимики сохраняем чистый диалог. Фоновый шум не должен шевелить губами.
save(cache / "dialogue.wav", dry)
(cache / "takes.json").write_text(json.dumps({"total": total, "turns": timing}, indent=2))
# За голосами добавляем тихий фон студии и ранние отражения звука.
room = audio["room"]
# Фиксированное зерно генератора делает фон воспроизводимым при повторной сборке.
rng = np.random.default_rng(room["seed"])
for c in range(2):
    bed = process(rng.normal(size=total * tick), room["filter"])
    noise[:, c] += bed * room["level"] / np.std(bed)
    # Берём отражение из противоположного канала с небольшой разницей в задержках.
    for delay, gain in room["reflections"]:
        delay += c * room["stereoDelay"]
        noise[delay:, c] += dry[:-delay, 1 - c] * gain

# Плавно гасим только фон, сохраняя уровень последней реплики.
fade = min(16000, len(noise))
noise[-fade:] *= np.linspace(1, 0, fade)[:, None]
save(cache / "mix.wav", dry + noise)
subprocess.run(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(cache / "mix.wav"),
        "-af",
        audio["loudness"] + f",aresample={hz}",
        "-ar",
        str(hz),
        str(cache / "master.wav"),
    ],
    check=True,
)

print("frames", total, "seconds", total / fps)
