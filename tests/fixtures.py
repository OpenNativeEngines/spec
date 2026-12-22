"""Read the public examples with exact decimals and unique object keys."""

import json
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "references"
EXAMPLES = ROOT / "examples"
DESCRIPTIONS = EXAMPLES / "describe"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key: {key}")
        result[key] = value
    return result


def nonfinite(value):
    raise ValueError(f"Expected a finite number, got {value}")


def parse(text):
    return json.loads(text, parse_float=Decimal, parse_constant=nonfinite,
                      object_pairs_hook=unique_object)


def read(path):
    return parse(path.read_text(encoding="utf-8"))


FIELDS = read(ROOT / "generate_audio.schema.json")["properties"]
OPTION_DEFAULTS = {
    "dit_precision": "BF16",
    "low_vram": False,
    "language_model_quantization": None,
}
