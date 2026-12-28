"""Привязка текста к записям ведущих и разбивка реплик на субтитры."""

import difflib
import functools
import itertools
import re
import wave
from pathlib import Path

import numpy as np
from PIL import ImageFont

from .common import load, save

v = Path(__file__).resolve().parents[1]


# Убираем различия в пунктуации и написании только для поиска совпадений.
# В субтитры попадёт исходный текст сценария.
def norm(t):
    return re.sub("[^а-яa-z0-9]", "", t.casefold().replace("ё", "е"))


def fit(times, n):
    return np.interp(np.arange(n), [x for x, y in times], [y for x, y in times])


# Каждый актёр записан отдельно. Номера выходных файлов соответствуют общему диалогу.
def track(root, role, rows, ep):
    stem = role
    with wave.open(str(root / (stem + ".wav"))) as w:
        assert w.getparams()[:3] == (1, 2, 24000)
        pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2")
    secs = len(pcm) / 24000
    words = load(root / (stem + ".json"))
    # Распознаватель возвращает микросекунды. Проверяем порядок слов и границы записи.
    if (
        not isinstance(words, list)
        or not words
        or any(
            not isinstance(w, dict)
            or not isinstance(w.get("text"), str)
            or not w["text"].strip()
            or any(type(w.get(k)) not in (int, float) for k in ("start_us", "end_us"))
            for w in words
        )
        or any(not 0 <= w["start_us"] < w["end_us"] <= (secs + 0.1) * 1e6 for w in words)
        or any(a["start_us"] > b["start_us"] for a, b in itertools.pairwise(words))
    ):
        raise ValueError("Check word times for " + role)
    # Сравниваем цепочки букв, чтобы расхождения в пробелах не сдвигали следующие слова.
    transcript = "".join(norm(w["text"]) for w in words)
    raw = ""
    offsets = []
    tokens = []
    # Для каждой реплики запоминаем её номер и позицию первой буквы в тексте роли.
    for i, (right, t) in enumerate(rows):
        if right != role:
            continue
        offsets.append((i, len(raw)))
        tokens.append(t.split())
        raw += norm(t)
    # Внутри слова точной разметки нет. Равномерно распределяем буквы по его длительности.
    rec = []
    for w in words:
        wlen = len(norm(w["text"]))
        rec.extend(np.linspace(w["start_us"] / 1e6, w["end_us"] / 1e6, wlen, endpoint=False))
    # Отключаем отсев частых символов, иначе на длинных записях пропадают обычные буквы.
    match = difflib.SequenceMatcher(None, raw, transcript, autojunk=False)
    pairs = [(0, 0)]
    for a, b, n in match.get_matching_blocks():
        if n:
            pairs.extend((a + j, rec[b + j]) for j in range(n))
    pairs.append((len(raw), secs))
    if match.ratio() < 0.8:
        raise ValueError("Transcript differs too much from the script for " + role)
    # Между совпавшими буквами восстанавливаем время по соседним точкам.
    pts = fit(pairs, len(raw) + 1)
    # При 24 кГц в окне из 240 отсчётов ровно 10 мс. По уровню сигнала ищем паузы.
    rms = (
        np.mean(pcm[: len(pcm) // 240 * 240].astype(float).reshape(-1, 240) ** 2, axis=1)
    ) ** 0.5
    loud = np.where(rms > max(75, np.percentile(rms, 95) * 0.033))[0] / 100
    if not loud.size:
        raise ValueError("No speech in " + stem)
    sil = [(a + 0.01, b) for a, b in itertools.pairwise(loud) if b - a > 0.085]
    # В fix.json можно задать точку разреза в секундах от начала записи роли.
    # Ключ указывает номер следующей реплики в общем сценарии, начиная с единицы.
    fixes = root / "fix.json"
    override = load(fixes).get(stem, {}) if fixes.exists() else {}
    cuts = [max(0, loud[0] - 0.065)]
    checks = []
    for i, o in offsets[1:]:
        # Сначала оцениваем стык по тексту, затем ищем рядом достаточно длинную тишину.
        target = (pts[o - 1] + pts[o]) / 2

        # Чем ближе середина паузы к стыку, тем лучше. После 650 мс длина уже не даёт выгоды.
        def cost(ab, target=target):
            a, b = ab
            return (
                max(0, a - target, target - b) * 1.35
                + abs((a + b) / 2 - target) * 0.26
                - min(0.65, b - a) * 0.67
            )

        gaps = [g for g in sil if g[0] > cuts[-1] + 0.2 and abs(sum(g) / 2 - target) < 1.4]
        a, b = min(gaps, key=cost) if gaps else (target, target)
        t = override.get(str(i + 1), round((a + b) / 2, 3))
        checks.append([i + 1, round(float(target), 2), round(float(b - a), 2), float(t)])
        cuts.append(t)
    # При короткой паузе требуем ручную границу, иначе легко срезать первый слог.
    if any(gap < 0.12 and str(i) not in override for i, target, gap, cut in checks):
        raise ValueError(f"No clean pause in {role}.wav, supply fix.json")
    cuts.append(min(secs, loud[-1] + 0.11))
    print(
        stem,
        "match",
        round(match.ratio(), 3),
        "check",
        [c for c in checks if c[2] < 0.24 or abs(c[1] - c[3]) > 0.55],
        flush=True,
    )
    save(
        ep / (stem + ".cuts.json"),
        {
            "match": match.ratio(),
            "cuts": checks,
            "transcript": " ".join(w["text"] for w in words),
        },
    )
    info = {}
    for k, (i, o) in enumerate(offsets):
        voiced = loud[(loud > cuts[k]) & (loud < cuts[k + 1])]
        if not voiced.size:
            # Оставляем до 55 мс перед голосом и до 110 мс после, в пределах своего фрагмента.
            raise ValueError("Missing audio for turn " + str(i + 1))
        st = max(cuts[k], voiced[0] - 0.055)
        end = min(cuts[k + 1], voiced[-1] + 0.11)
        assert end - st > 0.22, (stem, i)
        # Сглаживаем края, чтобы при склейке не возникали щелчки.
        data = pcm[round(st * 24000) : round(end * 24000)].copy()
        data[:100] = (data[:100] * np.linspace(0, 1, 100)).astype("i2")
        data[-120:] = (data[-120:] * np.linspace(1, 0, 120)).astype("i2")
        with wave.open(str(ep / "audio" / f"{i + 1}.wav"), "wb") as w:
            w.setparams((1, 2, 24000, 0, "NONE", ""))
            w.writeframes(data.tobytes())
        # Переводим метки слов из времени всей записи во время отдельного файла реплики.
        starts = []
        for word in tokens[k]:
            starts.append(max(0, float(pts[o] - st)))
            o += len(norm(word))
        info[i] = (end - st, starts)
    return info


@functools.lru_cache(None)
def font(size):
    return ImageFont.truetype(str(v / "assets/DejaVuSans-Bold.ttf"), size)


# Для переноса важна ширина набранного текста в пикселях, а не число букв.
@functools.lru_cache(None)
def width(s):
    return font(50).getlength(s)


def captions(t, starts, duration, speed):
    words = t.split()

    # Сначала пробуем одну строку. Для двух ищем более ровный перенос между словами.
    def layout(a, b):
        if width(" ".join(words[a:b])) <= 802:
            return [" ".join(words[a:b])]
        choices = []
        for k in range(a + 1, b):
            left, right = " ".join(words[a:k]), " ".join(words[k:b])
            x, y = width(left), width(right)
            if max(x, y) <= 940:
                choices.append(
                    (
                        abs(x - y)
                        + (
                            155
                            if words[k - 1].casefold()
                            in [
                                "с",
                                "на",
                                "у",
                                "о",
                                "за",
                                "и",
                                "а",
                                "от",
                                "из",
                                "в",
                                "к",
                                "по",
                                "для",
                            ]
                            else 0
                        ),
                        [left, right],
                    )
                )
        return min(choices)[1] if choices else None

    # Для каждого начала запоминаем лучший способ разбить весь остаток реплики.
    # Так удачная первая строка не оставит в конце одно короткое слово.
    @functools.lru_cache(None)
    def solve(a):
        if a == len(words):
            return 0, []
        opts = []
        for b in range(a + 1, min(len(words), a + 10) + 1):
            lines = layout(a, b)
            if not lines:
                continue
            dt = (duration if b == len(words) else starts[b]) - (starts[a] if a else 0)
            if dt < 0.45 and (a > 0 or b < len(words)):
                continue
            score, tail = solve(b)
            size = min(56, int(50 * 811 / max(width(s) for s in lines)))
            if size < 34:
                continue
            penalty = (
                13 + max(0, 1.05 - dt) * 12 + max(0, dt - 3.6) * 5 + max(0, 47 - size) * 0.65
            )
            if b < len(words):
                if words[b - 1][-1] in ".,!?…":
                    penalty -= 6
                elif len(words[b - 1]) <= 2:
                    penalty += 5
            opts.append(
                (
                    score + penalty,
                    [
                        [
                            # Первую подпись показываем сразу, остальные чуть раньше начала слова.
                            # Деление на скорость переводит метки в шкалу обработанного звука.
                            round(max(0, (starts[a] - 0.05) / speed), 3) if a else 0,
                            size,
                            *lines,
                        ]
                    ]
                    + tail,
                )
            )
        return min(opts) if opts else (9999, [])

    score, out = solve(0)
    if score >= 9999:
        raise ValueError("Caption layout failed. Shorten a word or provide explicit captions.")
    return out
