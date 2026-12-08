"""Focused tests for constrained scalar decoding and output validation."""

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from src.parser import ConstrainedDecoder


class _FakeModel:
    def __init__(self, vocabulary_path: str) -> None:
        self.vocabulary_path = vocabulary_path

    def get_path_to_vocab_file(self) -> str:
        return self.vocabulary_path


class ConstrainedDecoderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        vocabulary_path = Path(self.temp_dir.name) / "vocab.json"
        vocabulary_path.write_text(
            json.dumps({"a": 0}),
            encoding="utf-8",
        )
        self.decoder = ConstrainedDecoder(
            _FakeModel(str(vocabulary_path)),
            [
                {
                    "name": "add_numbers",
                    "parameters": {
                        "left": {"type": "number"},
                        "right": {"type": "number"},
                    },
                }
            ],
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_number_prefix_and_leading_zero_validation(self) -> None:
        self.assertTrue(ConstrainedDecoder._is_scalar_prefix(b"1e", "number"))
        self.assertFalse(
            ConstrainedDecoder._is_scalar_prefix(b"01", "number")
        )
        self.assertEqual(
            ConstrainedDecoder._scalar_complete_ends(b"1e", "number"),
            [1],
        )
        self.assertEqual(
            ConstrainedDecoder._scalar_complete_ends(b"01", "number"),
            [1],
        )
        self.assertIsNone(
            self.decoder._advance_segments(
                [("scalar", "number"), ("literal", b"}")],
                0,
                b"",
                b"01}",
            )
        )

    def test_string_escape_and_partial_utf8_validation(self) -> None:
        self.assertEqual(
            ConstrainedDecoder._string_status(b'"a\\nb"'),
            (True, 6),
        )
        self.assertEqual(
            ConstrainedDecoder._string_status(b'"\xe2'),
            (True, None),
        )
        self.assertEqual(
            ConstrainedDecoder._string_status(b'"\xff'),
            (False, None),
        )

    def test_boolean_completion_before_following_json(self) -> None:
        self.assertEqual(
            ConstrainedDecoder._scalar_complete_ends(b"true}", "boolean"),
            [4],
        )

    def test_unmatched_prompts_only_allow_defined_functions(self) -> None:
        segments = self.decoder._build_segments(
            "What is the weather in Paris?"
        )

        self.assertEqual(
            segments[1],
            ("choice", [b'"add_numbers"']),
        )

    def test_number_parameters_are_validated_as_floats(self) -> None:
        output = (
            b'{"prompt":"add them","name":"add_numbers",'
            b'"parameters":{"left":40,"right":2}}'
        )

        result: dict[str, Any] = self.decoder._validate_output(output)

        self.assertEqual(result["parameters"], {"left": 40.0, "right": 2.0})
        self.assertIs(type(result["parameters"]["left"]), float)


if __name__ == "__main__":
    unittest.main()
