# Проверки локальной сборки. Вызовы платных сервисов заменяем имитацией ответов.
import json
import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np

from studio import provider
from studio.common import ROOT, load, save
from studio.scenes import frame, options
from studio.story import prepare, validate
from studio.verify import stamp


class StudioTests(unittest.TestCase):
    # Каждый тест меняет собственную копию сценария, чтобы порядок запуска не влиял на результат.
    def setUp(self):
        self.ep = load(ROOT / "examples/ru/story.json")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    # Проверяем и описание эпизода, и формат поставляемых с ним записей.
    def test_shipped_examples(self):
        for f in (ROOT / "examples").glob("*/story.json"):
            ep = validate(load(f))
            for k in range(1, len(ep["turns"]) + 1):
                source = f.parent / (ep["turns"][k - 1]["speaker"] + ".wav")
                if not source.exists():
                    source = f.parent / "audio" / f"{k}.wav"
                with wave.open(str(source)) as w:
                    self.assertEqual(w.getparams()[:3], (1, 2, 24000))

    # Рисуем начало и конец каждой сценки на обоих языках, включая редкие варианты.
    def test_scene_catalog(self):
        for lang in ("ru", "id"):
            for cue in options(lang):
                with self.subTest(lang=lang, cue=cue):
                    for u in (0.02, 0.94):
                        self.assertEqual(frame(lang, cue, 1.5, u, "OK").size, (198, 82))

    def test_unknown_cue(self):
        self.ep["turns"][0]["scene"] = "unknown"
        with self.assertRaisesRegex(ValueError, "TV cue"):
            validate(self.ep)

    # После правки реплики нельзя выпускать ролик с субтитрами от предыдущей версии.
    def test_subtitle_edits(self):
        self.ep["turns"][0]["text"] = "Changed!"
        with self.assertRaisesRegex(ValueError, "Stale"):
            validate(self.ep)

    def test_no_initial_pause(self):
        self.ep["turns"][0]["gap"] = 1
        with self.assertRaisesRegex(ValueError, "immediately"):
            validate(self.ep)

    # Округление миллисекунд на границе минуты должно переносить единицу в старший разряд.
    def test_srt_rollover(self):
        self.assertEqual(stamp(902), "00:01:00,133")

    def test_align_at_pause(self):
        # В одной записи актёра две фразы. Подаём метки слов и проверяем,
        # что разрез попадёт в середину известной паузы между тонами.
        sr = 24000
        tone = np.rint(np.sin(np.arange(sr) * 0.14) * 9000).astype("<i2")
        with wave.open(str(self.path / "f.wav"), "wb") as f:
            f.setparams((1, 2, sr, 0, "NONE", ""))
            f.writeframes(tone.tobytes() + bytes(sr) + tone.tobytes())
        save(
            self.path / "f.json",
            [
                {"text": "Привет", "start_us": 0, "end_us": 1000000},
                {"text": "Мир", "start_us": 1500000, "end_us": 2500000},
            ],
        )
        ep = {
            "language": "ru",
            "title": "Тест",
            "cover": ["Раз", "Два"],
            "turns": [{"text": t, "speaker": "f", "scene": "pan"} for t in ("Привет", "Мир")],
        }
        out = self.path / "tmp"
        prepare(self.path, validate(ep), out)
        self.assertAlmostEqual(load(out / "f.cuts.json")["cuts"][0][-1], 1.25, delta=0.02)
        self.assertEqual(load(out / "episode.json")["turns"][1]["captions"][0][2], "Мир")

    # Подготовка черновика должна закончиться до заказа озвучки.
    @patch.dict(os.environ, STUDIO_TEXT_MODEL="test")
    @patch("studio.provider.post")
    def test_draft_review_boundary(self, post):
        src = self.path / "idea.txt"
        src.write_text("Test")
        post.return_value = json.dumps(
            {"choices": [{"message": {"content": json.dumps(self.ep)}}]}
        )
        provider.draft(src, self.path / "test", "ru")
        post.assert_called_once()
        self.assertFalse((self.path / "test/audio").exists())

    # Повторный запуск использует готовый голос. Изменившийся текст требует новой записи.
    @patch.dict(os.environ, STUDIO_SPEECH_MODEL="test", STUDIO_VOICE_A="a")
    @patch("studio.provider.post")
    def test_voice_cache(self, post):
        post.return_value = (ROOT / "examples/ru/audio/1.wav").read_bytes()
        self.ep["turns"] = self.ep["turns"][:1]
        provider.voice(self.path, self.ep)
        provider.voice(self.path, self.ep)
        self.ep["turns"][0]["text"] = "New line"
        with self.assertRaisesRegex(ValueError, "replace"):
            provider.voice(self.path, self.ep)
        post.assert_called_once()

    # Небезопасный адрес отклоняем до отправки запроса.
    @patch.dict(os.environ, STUDIO_API_BASE="http://example.org/v1")
    def test_remote_requires_https(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            provider.post("chat/completions", {})
