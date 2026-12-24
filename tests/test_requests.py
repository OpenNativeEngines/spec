"""Exercise the static text request rules. No device or tokenizer is involved."""

import re
import unittest
from decimal import Decimal

from fixtures import DESCRIPTIONS, EXAMPLES, FIELDS, OPTION_DEFAULTS, ROOT, parse, read


def invalid_field(request):
    if "caption" not in request:
        return "caption"
    text = {}
    for key, value in request.items():
        if key not in FIELDS:
            return key
        rule = FIELDS[key]
        if "enum" in rule:
            if value not in rule["enum"]:
                return key
        elif rule["type"] == "string":
            if not isinstance(value, str):
                return key
            text[key] = value.replace("\r\n", "\n").replace("\r", "\n")
            if any(marker in value for marker in ("\0", "<|", "<think>", "</think>")):
                return key
        elif rule["type"] == "boolean":
            if type(value) is not bool:
                return key
        else:
            types = (int,) if rule["type"] == "integer" else (int, Decimal)
            if type(value) not in types or not rule["minimum"] <= value <= rule["maximum"]:
                return key
            if "multipleOf" in rule and value % rule["multipleOf"]:
                return key

    caption = text["caption"]
    lyrics = text.get("lyrics", "")
    if not caption.strip(" \t\n") or len((caption + lyrics).encode()) > 4000:
        return "caption"
    language = text.get("language", "zxx")
    if not re.fullmatch("[a-z]{2}" if lyrics else "zxx", language):
        return "language"
    keyscale = text.get("keyscale", FIELDS["keyscale"]["default"])
    if "\n" in keyscale or not 1 <= len(keyscale.encode()) <= 32:
        return "keyscale"


def problem(request, options):
    if not isinstance(request, dict):
        return "invalid_request", "--request"
    if request.get("mode") == "replay":
        return "unsupported_option", "mode"
    field = invalid_field(request)
    if field is not None:
        return "invalid_request", field
    for key in OPTION_DEFAULTS:
        if key in request and (key not in options or request[key] not in options[key]["values"]):
            return "unsupported_option", key


class TextRequests(unittest.TestCase):
    def test_schema_requires_only_caption_and_rejects_unknown_fields(self):
        schema = read(ROOT / "generate_audio.schema.json")
        self.assertEqual(schema["type"], "object")
        self.assertEqual(schema["required"], ["caption"])
        self.assertIs(schema["additionalProperties"], False)
        defaults = {k: v["default"] for k, v in FIELDS.items() if "default" in v}
        self.assertIsNone(problem({"caption": "Solo piano", **defaults}, {}))

    def test_same_piano_for_both_engines(self):
        request = read(EXAMPLES / "piano.json")
        for name in ("flash-vulkan", "flash-mlx"):
            audio = read(DESCRIPTIONS / f"{name}.json")["operations"]["generate_audio"]
            self.assertIsNone(problem(request, audio["options"]))
            rate = audio["output"]["sample_rate_hz"]
            self.assertEqual(request["duration_seconds"] * rate, 480000)

    def test_precision_request_needs_a_declaring_engine(self):
        request = read(EXAMPLES / "precision.json")
        for name, expected in (
            ("flash-vulkan", ("unsupported_option", "dit_precision")),
            ("flash-mlx", None),
        ):
            with self.subTest(name=name):
                audio = read(DESCRIPTIONS / f"{name}.json")["operations"]["generate_audio"]
                self.assertEqual(problem(request, audio["options"]), expected)

    def test_no_implicit_options(self):
        options = read(DESCRIPTIONS / "options.json")["operations"]["generate_audio"]["options"]
        self.assertEqual(options.keys(), OPTION_DEFAULTS.keys())
        request = read(EXAMPLES / "precision.json")
        self.assertIsNone(problem(request, options))
        self.assertEqual(problem(request, {}), ("unsupported_option", "dit_precision"))
        subset = {"dit_precision": {"values": ["BF16"]}}
        self.assertEqual(problem(request, subset), ("unsupported_option", "dit_precision"))
        for key, entry in options.items():
            for value in entry["values"]:
                single = {"caption": "Piano", key: value}
                self.assertIsNone(problem(single, {key: entry}))
                self.assertEqual(problem(single, {}), ("unsupported_option", key))

    def test_text_only_mode(self):
        self.assertEqual(problem({"mode": "replay"}, {}), ("unsupported_option", "mode"))
        request = {"mode": "unknown", "caption": "Piano"}
        self.assertEqual(problem(request, {}), ("invalid_request", "mode"))

    def test_invalid_values_precede_unsupported_options(self):
        request = {"caption": "Piano", "dit_precision": "4-bit", "bpm": 0}
        self.assertEqual(problem(request, {}), ("invalid_request", "bpm"))

    def test_valid_boundaries(self):
        for n in range(1, 769):
            request = {"caption": "Piano", "duration_seconds": n * Decimal("0.04")}
            self.assertIsNone(problem(request, {}))
        request = {
            "caption": "é" * 1999, "lyrics": "\r\nA", "language": "en",
            "seed": 4294967295, "steps": 64, "bpm": 300, "timesignature": 16,
        }
        self.assertIsNone(problem(request, {}))

    def test_invalid_inputs(self):
        for text in ('{"caption":"a","caption":"b"}', '{"bpm":NaN}', '{"seed":Infinity}'):
            with self.assertRaises(ValueError):
                parse(text)
        for value in (None, [], "piano", 1, True):
            with self.subTest(value=value):
                self.assertEqual(problem(value, {}), ("invalid_request", "--request"))
        self.assertEqual(problem({}, {}), ("invalid_request", "caption"))
        vocal = {"caption": "A", "lyrics": "B"}
        self.assertEqual(problem(vocal, {}), ("invalid_request", "language"))
        self.assertEqual(problem(read(EXAMPLES / "invalid-duration.json"), {}),
                         ("invalid_request", "duration_seconds"))
        for key, values in {
            "caption": [None, " \r\n", "<|", "<think>", "</think>", "\0", "é" * 2001],
            "duration": [10], "duration_seconds": [0, 31, True, "10", Decimal("1.00000000000000001")],
            "seed": [-1, 4294967296, Decimal("1.0")], "bpm": [0, 301, False],
            "timesignature": ["4", 17], "keyscale": ["", "C\rD", "é" * 17],
            "language": ["en"], "steps": [0, 65], "sampler": ["euler50"],
            "dit_precision": ["INT4"], "low_vram": [1], "language_model_quantization": [4],
        }.items():
            for value in values:
                with self.subTest(field=key, value=value):
                    request = {"caption": "A", key: value}
                    self.assertEqual(problem(request, {}), ("invalid_request", key))
