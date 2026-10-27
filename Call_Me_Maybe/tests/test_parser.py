"""Tests for schema-constrained function-call generation."""

import json
from pathlib import Path
import tempfile
import unittest
from typing import Any

from pydantic import ValidationError

from src.parser import ConstrainedDecoder
from src.validator import build_dynamic_function_model


_FUNCTIONS: list[dict[str, Any]] = [
    {
        "name": "fn_add_numbers",
        "description": "Add two numbers.",
        "parameters": {
            "a": {"type": "number"},
            "b": {"type": "number"},
        },
    },
    {
        "name": "fn_describe",
        "description": "Return details.",
        "parameters": {
            "text": {"type": "string"},
            "count": {"type": "integer"},
            "active": {"type": "boolean"},
        },
    },
]


class FakeSDKModel:
    """Provide character-level tokens and deterministic next-token logits."""

    def __init__(self, directory: str, output: dict[str, Any]) -> None:
        self.vocab_path = Path(directory) / "vocab.json"
        vocabulary = {chr(token_id): token_id for token_id in range(33, 127)}
        vocabulary["Ġ"] = 32
        self.vocab_path.write_text(
            json.dumps(vocabulary),
            encoding="utf-8",
        )
        self.target = json.dumps(
            output, ensure_ascii=True, separators=(",", ":")
        ).encode("ascii")
        self.context_length: int | None = None

    def encode(self, text: str) -> list[int]:
        if not text.isascii():
            raise ValueError("The test tokenizer accepts ASCII text only.")
        token_ids = [
            32 if character == " " else ord(character) for character in text
        ]
        if self.context_length is None:
            self.context_length = len(token_ids)
        return token_ids

    def get_logits_from_input_ids(self, input_ids: list[int]) -> list[float]:
        if self.context_length is None:
            raise AssertionError("The model prompt was not encoded.")
        target_index = len(input_ids) - self.context_length
        if target_index >= len(self.target):
            raise AssertionError(
                "Generation requested a token after the target."
            )
        logits = [-100.0] * 127
        logits[self.target[target_index]] = 100.0
        return logits

    def get_path_to_vocab_file(self) -> str:
        return str(self.vocab_path)


class ConstrainedDecoderTests(unittest.TestCase):
    def generate(
        self, prompt: str, output: dict[str, Any]
    ) -> dict[str, Any]:
        with tempfile.TemporaryDirectory() as directory:
            model = FakeSDKModel(directory, output)
            decoder = ConstrainedDecoder(model, _FUNCTIONS)
            return decoder.generate(prompt)

    def test_generates_selected_function_with_numeric_parameters(self) -> None:
        prompt = "What is 40 plus 2?"
        expected = {
            "prompt": prompt,
            "name": "fn_add_numbers",
            "parameters": {"a": 40.0, "b": 2.0},
        }

        self.assertEqual(self.generate(prompt, expected), expected)

    def test_generates_string_integer_boolean_and_escaped_text(self) -> None:
        prompt = "Describe the text."
        expected = {
            "prompt": prompt,
            "name": "fn_describe",
            "parameters": {
                "text": 'She said "hello" at C:\\temp',
                "count": 3,
                "active": True,
            },
        }

        self.assertEqual(self.generate(prompt, expected), expected)

    def test_dynamic_schema_rejects_extra_fields(self) -> None:
        result_model = build_dynamic_function_model(_FUNCTIONS[0])

        with self.assertRaises(ValidationError):
            result_model.model_validate(
                {
                    "prompt": "Add two numbers.",
                    "name": "fn_add_numbers",
                    "parameters": {"a": 1, "b": 2, "extra": "not allowed"},
                }
            )


if __name__ == "__main__":
    unittest.main()
