"""Сценарии с ошибками, сбои провайдера и контроль результата без платных вызовов."""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import numpy as np
from PIL import Image

from studio import provider
from studio.common import ROOT, load, save
from studio.quality import frozen_segments, html_report
from studio.scenes import frame
from studio.story import check_wave, prepare, validate
from studio.timing import FPS, tick_at


class InputTests(unittest.TestCase):
    def setUp(self):
        self.story = load(ROOT / "examples/ru/story.json")
        self.row = self.story["turns"][0]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def test_field_path_in_error(self):
        for bad in ("2.4", True, None, float("nan"), float("inf"), -1):
            self.row["captions"][1][0] = bad
            with (
                self.subTest(value=bad),
                self.assertRaisesRegex(ValueError, r"turns\[0\].captions\[1\]"),
            ):
                validate(self.story)

    def test_caption_area(self):
        for bad in ("W" * 48, 42, "a\nb"):
            self.row["captions"][0][2] = bad
            with self.subTest(value=bad), self.assertRaisesRegex(ValueError, "width"):
                validate(self.story)

    def test_bad_field_types(self):
        for key in ("emotion", "scene", "gap", "speed"):
            row = load(ROOT / "examples/ru/story.json")
            row["turns"][0][key] = []
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(row)

    def test_broken_header_and_truncated_samples(self):
        path = self.path / "bad.wav"
        for raw in (b"RIFF", (ROOT / "examples/ru/audio/1.wav").read_bytes()[:-128]):
            path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError, "bad.wav"):
                check_wave(path)

    def test_real_voice_cut_without_caption_hints(self):
        src = ROOT / "examples/aligned"
        ep = validate(load(src / "story.json"))
        self.assertTrue(all("captions" not in r for r in ep["turns"]))
        prepare(src, ep, self.path)
        for role in ("a", "f"):
            cuts = load(self.path / f"{role}.cuts.json")
            self.assertEqual(cuts["match"], 1)
            self.assertGreater(cuts["cuts"][0][2], 0.4)
        self.assertEqual(len(list((self.path / "audio").glob("*.wav"))), 4)

    def test_bad_word_timestamp(self):
        src = ROOT / "examples/aligned"
        (self.path / "a.wav").write_bytes((src / "a.wav").read_bytes())
        save(self.path / "a.json", [{"text": "Что", "start_us": "0"}])
        with self.assertRaisesRegex(ValueError, "word times"):
            prepare(self.path, load(src / "story.json"), self.path / "temp")

    @patch.dict(os.environ, STUDIO_API_BASE="https://example.org/v1")
    @patch("studio.provider.request.build_opener")
    def test_quota_error_not_retried(self, build):
        build.return_value.open.side_effect = HTTPError(
            "https://example.org", 429, "quota", {}, None
        )
        with self.assertRaisesRegex(RuntimeError, "429"):
            provider.post("audio/speech", {})
        build.return_value.open.assert_called_once()

    @patch.dict(os.environ, STUDIO_SPEECH_MODEL="demo", STUDIO_VOICE_A="demo")
    @patch("studio.provider.post", return_value=b"not a wav")
    def test_invalid_provider_data_not_cached(self, post):
        with self.assertRaisesRegex(ValueError, "WAV"):
            provider.voice(self.path, {"turns": [self.row]})
        self.assertFalse(list(self.path.rglob("*.wav")))

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "Install requirements-dev.txt")
    def test_schema(self):
        from jsonschema import Draft202012Validator

        schema = load(ROOT / "schema/story.schema.json")
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        for path in (ROOT / "examples").glob("*/story.json"):
            validator.validate(load(path))
        self.row["captions"][1][0] = "2"
        self.assertFalse(validator.is_valid(self.story))


class VisualTests(unittest.TestCase):
    def test_tick_halfway_matches_node(self):
        self.assertEqual(tick_at(0.5 / FPS), 1)

    def test_still_speaker_ignores_other_actor(self):
        images = np.zeros((2 * FPS, 96, 270), np.uint8)
        images[1, :, 40:80] = 255
        turn = [{"speaker": "f", "start": 0, "end": 2}]
        self.assertEqual(len(frozen_segments(images, turn, False)), 1)
        images[1, 50:56, 183:193] = 255
        self.assertEqual(frozen_segments(images, turn, False), [])
        self.assertEqual(len(frozen_segments(images, turn, True)), 1)

    def test_scene_reference_pixels(self):
        # Усреднение по ячейкам оставляет небольшой допуск для разных версий FreeType.
        refs = load(ROOT / "tests/scenes.json")
        for name, expected in refs.items():
            lang, cue = name.split(":", 1)
            pic = frame(lang, cue, 1.8, 0.78, "OK").resize((18, 8), Image.Resampling.BOX)
            diff = np.abs(np.array(pic, dtype=float) - np.array(expected).reshape(8, 18, 3))
            with self.subTest(name=name):
                self.assertLess(diff.mean(), 2)
                self.assertLess(diff.max(), 45)

    def test_html_escapes_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "check.jpg").write_bytes(b"")
            html_report(
                path,
                {
                    "title": "<b>title</b>",
                    "duration": 2,
                    "frames": 60,
                    "captions": 2,
                    "driftMs": 0,
                    "maxCueErrorMs": 0,
                    "speech": 1,
                    "outro": None,
                    "motionWarnings": [],
                    "sha256": "abc",
                },
            )
            self.assertIn("&lt;b&gt;", (path / "report.html").read_text("utf8"))
