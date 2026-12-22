"""Guard the public schema independently of the example request checker."""

import unittest
from decimal import Decimal

from fixtures import FIELDS, ROOT, read


class RequestSchema(unittest.TestCase):
    def test_caption_requires_content(self):
        pattern = FIELDS["caption"]["pattern"]
        for caption in ("", " ", "\r\n\t"):
            self.assertNotRegex(caption, pattern)
        for caption in ("Piano", " 夜 ", "\nA"):
            self.assertRegex(caption, pattern)

    def test_keyscale_is_a_single_line_with_length_bounds(self):
        keyscale = FIELDS["keyscale"]
        self.assertEqual((keyscale["minLength"], keyscale["maxLength"]), (1, 32))
        forbidden = keyscale["not"]["pattern"]
        self.assertNotRegex("D minor", forbidden)
        for separator in ("\r", "\n"):
            self.assertRegex(f"C{separator}major", forbidden)

    def test_lyrics_select_the_language_rule(self):
        schema = read(ROOT / "generate_audio.schema.json")
        self.assertEqual(schema["if"], {
            "required": ["lyrics"], "properties": {"lyrics": {"minLength": 1}},
        })
        self.assertEqual(schema["then"], {
            "required": ["language"],
            "properties": {"language": {"pattern": "^[a-z]{2}$", "maxLength": 2}},
        })
        self.assertEqual(schema["else"], {
            "properties": {"language": {"const": "zxx", "default": "zxx"}},
        })

    def test_duration_uses_exact_music_frames(self):
        duration = FIELDS["duration_seconds"]
        self.assertEqual(duration["multipleOf"], Decimal("0.04"))
        self.assertEqual(Decimal("0.28") / duration["multipleOf"], 7)
