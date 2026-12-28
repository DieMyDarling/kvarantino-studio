"""Проверка сценария и подготовка реплик, жестов и субтитров к постановке."""

import re
import shutil
import wave

from .alignment import captions, font, track
from .common import save
from .scenes import GENERIC, options

# Номера вариантов глаз Алекса в атласе. Лягушка получает название эмоции напрямую.
EMOTIONS = {
    "neutral": 0,
    "skeptical": 5,
    "surprised": 4,
    "happy": 2,
    "angry": 5,
    "sly": 5,
    "laughing": 2,
}


# Ошибки входного сценария показываем пользователю до запуска тяжёлых этапов.
def require(value, message):
    if not value:
        raise ValueError(message)


def validate(ep):
    require(isinstance(ep, dict), "Expected a story object")
    require(ep.get("language") in ("ru", "id"), "Choose ru or id")
    require(
        isinstance(ep.get("title"), str) and 0 < len(ep["title"].strip()) <= 120,
        "Missing or long title",
    )
    for flag in ("solo", "outro"):
        require(type(ep.get(flag, False)) is bool, "Expected boolean " + flag)
    require(
        not (ep.get("solo") and ep.get("outro") and ep["language"] == "id"),
        "No solo outro for id",
    )
    # Проверяем обе строки при минимальном размере шрифта обложки.
    # Фактический кегль для каждой строки подберёт модуль screen.
    cover = ep.get("cover")
    require(
        isinstance(cover, list)
        and len(cover) == 2
        and all(
            isinstance(s, str) and s.strip() and len(s) <= 42 and font(34).getlength(s) < 750
            for s in cover
        ),
        "Cover needs two short lines",
    )
    turns = ep.get("turns")
    require(isinstance(turns, list) and 1 <= len(turns) <= 80, "Expected 1–80 turns")
    for i, row in enumerate(turns):
        why = f" at turn {i + 1}"
        require(isinstance(row, dict), "Expected an object" + why)
        require(
            row.get("speaker") in (["f"] if ep.get("solo") else ["a", "f"]),
            "Bad speaker" + why,
        )
        require(
            isinstance(row.get("text"), str) and 0 < len(row["text"].strip()) <= 600,
            "Invalid text" + why,
        )
        require(row.get("emotion", "neutral") in EMOTIONS, "Invalid expression" + why)
        require(row.get("scene") in options(ep["language"]), "Unknown TV cue" + why)
        # Универсальным сценам нужна подпись. В сюжетных сценках текст уже задан.
        if row["scene"] in GENERIC:
            label = row.get("label")
            require(
                isinstance(label, str)
                and label.strip()
                and len(label) <= 24
                and font(8).getlength(label) < 175,
                "Use a short TV label" + why,
            )
        for k, lo, hi in [("gap", 0, 4), ("speed", 0.5, 2)]:
            val = row.get(k, lo)
            require(type(val) in (int, float) and lo <= val <= hi, "Invalid " + k + why)
        # Превью накладывается поверх первой реплики. Пауза в начале оставила бы его без речи.
        if i == 0:
            require(row.get("gap", 0) == 0, "First turn must start immediately")
        # В ручной разметке время отсчитывается от начала обработанной реплики.
        # Сверяем и порядок смены строк, и текст после возможных правок сценария.
        if "captions" in row:
            cs = row["captions"]
            require(
                isinstance(cs, list)
                and cs
                and all(isinstance(c, list) and len(c) in (3, 4) for c in cs)
                and cs[0][0] == 0,
                "Captions must start at 0" + why,
            )
            last = -1
            for start, size, *lines in cs:
                require(
                    start > last
                    and type(size) is int
                    and 20 <= size <= 56
                    and 1 <= len(lines) <= 2
                    and all(s.strip() and font(size).getlength(s) <= 840 for s in lines),
                    "Check caption timing or width" + why,
                )
                last = start
            require(
                " ".join(row["text"].split()) == " ".join(s for c in cs for s in c[2:]),
                "Stale caption text" + why,
            )
    return ep


def prepare(src, ep, work):
    audio = work / "audio"
    audio.mkdir(exist_ok=True, parents=True)
    rows = ep["turns"]
    # Для сплошной записи роли используем метки слов из распознавания.
    # Можно записать одного ведущего целиком, а второго отдельными дублями.
    aligned = {}
    for role in {t["speaker"] for t in rows}:
        if (src / (role + ".wav")).exists():
            aligned.update(track(src, role, [(t["speaker"], t["text"]) for t in rows], work))
    turns = []
    # Номер WAV соответствует месту в общем диалоге независимо от того, кто говорит.
    for j, row in enumerate(rows):
        name = str(j + 1) + ".wav"
        if j in aligned:
            span, starts = aligned[j]
        else:
            with wave.open(str(src / "audio" / name)) as file:
                require(
                    file.getparams()[:3] == (1, 2, 24000),
                    f"Expected mono 24 kHz PCM16 in {name}",
                )
                span = file.getnframes() / 24000
            shutil.copyfile(src / "audio" / name, audio / name)
            # Если у отдельного дубля нет меток, оцениваем начало слова по доле
            # символов перед ним. Длинные паузы эта оценка не учитывает.
            line = " ".join(row["text"].split())
            starts = [span * m.start() / len(line) for m in re.finditer(r"\S+", line)]
        who = row["speaker"]
        mood = row.get("emotion", "neutral")
        accent = mood in ("surprised", "angry")
        # Говорящий подчёркивает мысль жестом, слушатель реагирует позой и взглядом.
        pose = "accent" if accent else "explain" if len(row["text"]) > 55 else "rest"
        idle = "fold" if mood in ("skeptical", "sly") else "rest"
        speed = row.get("speed", 1)
        # Явная разбивка имеет приоритет над автоматической.
        cues = row.get("captions") or captions(row["text"], starts, span, speed)
        turns.append(
            {
                "text": row["text"],
                "speaker": who,
                "alex": [
                    pose if who == "a" else idle,
                    EMOTIONS[mood],
                    2 if mood in ("happy", "sly") else 0,
                ],
                "frog": [pose if who == "f" else idle, mood],
                "captions": cues,
                "gap": row.get("gap", 0 if j == 0 else 0.18),
                "speed": speed,
            }
        )
    # Микшер и аниматор читают один план постановки из рабочего каталога.
    save(
        work / "episode.json",
        {
            "ending": "solo" if ep.get("solo") else ep["language"],
            "title": ep["title"],
            "language": ep["language"],
            "turns": turns,
            "solo": ep.get("solo", False),
            "outro": ep.get("outro", False),
            "nod": [],
        },
    )
