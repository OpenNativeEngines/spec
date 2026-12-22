"""Check report consistency against the scope of each example command."""

import unittest

from fixtures import DESCRIPTIONS, EXAMPLES, read


VULKAN = read(DESCRIPTIONS / "flash-vulkan.json")


class Reports(unittest.TestCase):
    def test_check_scopes(self):
        examples = read(EXAMPLES / "checks.json")
        self.assertEqual(len(examples), 5)
        for command, report in examples.items():
            with self.subTest(command=command):
                args = command.split()
                request = "--request" in args
                model = "--model" in args
                probe = not request or model or "--device" in args
                device = VULKAN["default_device"] if probe else None
                if "--device" in args:
                    device = args[args.index("--device") + 1]
                self.assertIs(report["available"], True if probe else None)
                self.assertEqual(report["device"], device)
                self.assertIs(report["model_verified"], model)
                expected = "verified" if model else "static"
                self.assertEqual(report["request_check"], expected if request else "unchecked")
                self.assertNotIn("error", report)

    def test_failure_reports(self):
        examples = read(EXAMPLES / "errors.json")
        expected = {
            "check --request missing.json": ("invalid_request", "--request"),
            "check --model missing": ("model_missing", "--model"),
            "check --device Vulkan99 --model missing": ("model_missing", "--model"),
            "check --model wrong-revision": ("model_invalid", "--model"),
            "check --device Vulkan99": ("device_unavailable", "--device"),
            "check --request examples/invalid-duration.json": ("invalid_request", "duration_seconds"),
            "check --request examples/precision.json": ("unsupported_option", "dit_precision"),
            "generate_audio --model DIR --request examples/piano.json --output piano.wav":
                ("draft_required", "--draft"),
        }
        self.assertEqual(examples.keys(), expected.keys())
        for command, report in examples.items():
            with self.subTest(command=command):
                self.assertIs(report["available"], False)
                error = report["error"]
                self.assertEqual((error["code"], error["field"]), expected[command])
                self.assertTrue(error["message"].strip())
                self.assertTrue(error["hint"].strip())
                self.assertNotIn("request_check", report)

    def test_audio_report_matches_description_and_request(self):
        report = read(EXAMPLES / "generated.json")
        audio = VULKAN["operations"][report["operation"]]
        self.assertEqual(report["status"], audio["status"])
        self.assertIn(report["mode"], audio["modes"])
        self.assertEqual(report["revision"], VULKAN["model"]["revision"])
        self.assertEqual(report["device"], VULKAN["default_device"])
        for key in ("encoding", "sample_rate_hz", "channels"):
            self.assertEqual(report[key], audio["output"][key])
        duration = read(EXAMPLES / "piano.json")["duration_seconds"]
        self.assertEqual(report["sample_frames"], duration * report["sample_rate_hz"])
