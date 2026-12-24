"""Check what may enter each section of the generated matrix."""

import unittest

from fixtures import DESCRIPTIONS, FIELDS, OPTION_DEFAULTS, ROOT, SOURCES, read
from matrix import render


class Descriptions(unittest.TestCase):
    def test_sources_and_examples(self):
        for directory in (SOURCES, DESCRIPTIONS):
            paths = sorted(directory.glob("*.json"))
            self.assertTrue(paths)
            for path in paths:
                with self.subTest(path=path):
                    data = read(path)
                    for field in ("engine", "target", "backend"):
                        self.assertTrue(data[field].strip())
                    self.assertTrue(data["model"]["id"].strip())
                    revision = data["model"]["revision"]
                    self.assertTrue(revision is None or revision.strip())
                    for field in ("available", "model_verified", "request_check"):
                        self.assertNotIn(field, data)
                    if directory == SOURCES:
                        repo = f"https://github.com/OpenNativeEngines/{data['engine']}/tree"
                        self.assertEqual(data["source"].rsplit("/", 1)[0], repo)
                        self.assertRegex(data["source"].split("/")[-1], "^[0-9a-f]{40}$")
                        self.assertIsInstance(data["has_describe"], bool)
                        self.assertIsInstance(data["checks"], list)
                    else:
                        self.assertNotIn("source", data)
                        self.assertTrue(data["default_device"].strip())
                        self.assertEqual(set(data["checks"].values()), {"draft"})
                        self.assertIn("generate_audio", data["operations"])
                    self.assertLessEqual(set(data["checks"]), {"device", "model", "request"})
                    for audio in data["operations"].values():
                        self.check_audio(audio)

    def check_audio(self, audio):
        self.assertEqual(audio["status"], "draft")
        self.assertIs(audio["opt_in"], True)
        self.assertEqual(audio["opt_in_flag"], "--draft")
        self.assertIsInstance(audio["modes"]["text"], dict)
        output = audio["output"]
        self.assertEqual(output["format"], "wav")
        self.assertEqual((output["sample_rate_hz"], output["channels"]), (48000, 2))
        self.assertIn(output["encoding"], {"f32le", "s24le"})
        for key, option in audio["options"].items():
            self.assertIn(key, OPTION_DEFAULTS)
            self.assertEqual(option["name"], FIELDS[key]["title"])
            self.assertEqual(option["status"], "draft")
            choices = option["values"]
            self.assertIsInstance(choices, list)
            self.assertTrue(choices)
            self.assertEqual(len(choices), len(set(choices)))
            default = option["default"]
            self.assertIs(type(default), type(OPTION_DEFAULTS[key]))
            if key != "dit_precision" or "BF16" in choices:
                self.assertEqual(default, OPTION_DEFAULTS[key])
            if key == "low_vram":
                self.assertTrue(all(type(value) is bool for value in choices))
            else:
                self.assertLessEqual(set(choices), set(FIELDS[key]["enum"]))
            if default is not None:
                self.assertIn(default, choices)

    def test_dit_without_bf16_uses_a_declared_default(self):
        audio = read(DESCRIPTIONS / "options.json")["operations"]["generate_audio"]
        dit = audio["options"]["dit_precision"]
        dit["values"] = ["8-bit", "4-bit"]
        dit["default"] = "8-bit"
        self.check_audio(audio)
        dit["default"] = "BF16"
        with self.assertRaises(AssertionError):
            self.check_audio(audio)

    def test_mlx_source_matches_the_example_declaration(self):
        source = read(SOURCES / "flash-mlx.json")
        example = read(DESCRIPTIONS / "flash-mlx.json")
        self.assertIs(source["has_describe"], True)
        self.assertCountEqual(source["checks"], example["checks"])
        for key in ("engine", "backend", "target", "model", "operations"):
            self.assertEqual(source[key], example[key])

    def test_vulkan_source_declares_request_checks_and_language_model_selection(self):
        source = read(SOURCES / "flash-vulkan.json")
        self.assertIs(source["has_describe"], True)
        self.assertCountEqual(source["checks"], ["device", "model", "request"])
        audio = source["operations"]["generate_audio"]
        self.assertCountEqual(audio["modes"], ["text", "replay"])
        self.assertEqual(audio["output"]["encoding"], "f32le")
        options = audio["options"]
        self.assertEqual(set(options), {"language_model_quantization"})
        quantization = options["language_model_quantization"]
        self.assertCountEqual(quantization["values"], ["8-bit", "4-bit"])
        self.assertIsNone(quantization["default"])

    def test_matrix_is_current(self):
        matrix = (ROOT / "COMPATIBILITY.md").read_text(encoding="utf-8")
        self.assertEqual(matrix, render(), "Run python3 -B tests/matrix.py after editing descriptions")
