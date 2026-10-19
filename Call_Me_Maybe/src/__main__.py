"""Command-line entry point for constrained function calling."""

import argparse
from importlib import import_module
import json
import sys
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from src.parser import ConstrainedDecoder
from src.validator import FunctionDefinition


_DEFAULT_FUNCTIONS_PATH = "data/input/functions_definition.json"
_DEFAULT_PROMPTS_PATH = "data/input/function_calling_tests.json"
_SCHOOL_INPUT_DIRECTORY = Path("data/data/input")


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Convert natural-language requests into function calls."
    )
    parser.add_argument(
        "--functions_definition",
        default=_DEFAULT_FUNCTIONS_PATH,
        help="Path to the function-definition JSON file.",
    )
    parser.add_argument(
        "--input",
        default=_DEFAULT_PROMPTS_PATH,
        help="Path to the prompts JSON file.",
    )
    parser.add_argument(
        "--output",
        default="data/output/function_calling_results.json",
        help="Path to the output JSON file.",
    )
    return parser.parse_args()


def resolve_default_input(file_path: str, default_path: str) -> str:
    """Fall back to the supplied school data layout when needed."""
    if file_path != default_path or Path(file_path).exists():
        return file_path
    school_path = _SCHOOL_INPUT_DIRECTORY / Path(default_path).name
    return str(school_path) if school_path.is_file() else file_path


def load_model() -> Any:
    """Load the supplied SDK class from either supported package layout."""
    try:
        model_class = getattr(
            import_module("llm_sdk"), "Small_LLM_Model"
        )
    except AttributeError:
        model_class = getattr(
            import_module("llm_sdk.llm_sdk"), "Small_LLM_Model"
        )
    return model_class()


def load_json_file(file_path: str) -> Any:
    """Load JSON and report missing, unreadable, or invalid input files."""
    path = Path(file_path)
    try:
        with path.open("r", encoding="utf-8") as json_file:
            return json.load(json_file)
    except FileNotFoundError as error:
        raise ValueError(
            f"Input file does not exist: {path}"
        ) from error
    except OSError as error:
        raise ValueError(
            f"Could not read input file {path}: {error}"
        ) from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {path}: {error}") from error


def validate_inputs(
    functions_data: Any, tests_data: Any
) -> tuple[list[dict[str, Any]], list[str]]:
    """Validate both input-file shapes before loading the language model."""
    if not isinstance(functions_data, list) or not functions_data:
        raise ValueError(
            "Function definitions must be a non-empty JSON array."
        )
    functions: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    try:
        for item in functions_data:
            function = FunctionDefinition.model_validate(item)
            if not function.name:
                raise ValueError("Function names must not be empty.")
            if function.name in seen_names:
                raise ValueError(
                    f"Duplicate function name: {function.name!r}."
                )
            seen_names.add(function.name)
            functions.append(function.model_dump())
    except ValidationError as error:
        raise ValueError(
            f"Invalid function definition: {error}"
        ) from error

    if not isinstance(tests_data, list):
        raise ValueError("Prompt input must be a JSON array.")
    prompts: list[str] = []
    for index, item in enumerate(tests_data):
        if not isinstance(item, dict) or not isinstance(
            item.get("prompt"), str
        ):
            raise ValueError(
                f"Prompt entry {index + 1} must be an object with a string "
                "'prompt' field."
            )
        prompts.append(item["prompt"])
    return functions, prompts


def main() -> int:
    """Run inference and write validated function calls to the output file."""
    args = parse_arguments()
    try:
        functions_path = resolve_default_input(
            args.functions_definition, _DEFAULT_FUNCTIONS_PATH
        )
        prompts_path = resolve_default_input(args.input, _DEFAULT_PROMPTS_PATH)
        raw_functions = load_json_file(functions_path)
        raw_tests = load_json_file(prompts_path)
        functions_data, prompts = validate_inputs(raw_functions, raw_tests)

        model = load_model()
        decoder = ConstrainedDecoder(model, functions_data)
        results = [decoder.generate(prompt) for prompt in prompts]

        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as output_file:
            json.dump(results, output_file, indent=2, ensure_ascii=False)
            output_file.write("\n")
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Generated {len(results)} function calls in {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
