*This project has been created as part of the 42 curriculum by fida-sil.*

# Call Me Maybe

## Description

Call Me Maybe converts a natural-language request into a structured function
call. It uses the `Qwen/Qwen3-0.6B` language model through the provided
`llm_sdk` package. The model chooses a function and generates the argument
values; Python does not select functions or extract arguments with keyword
heuristics.

The generated result contains exactly `prompt`, `name`, and `parameters`.
Pydantic models built from `functions_definition.json` validate each result.

## Instructions

The project requires Python 3.10 or later and `uv`. Install the project and its
dependencies from the repository directory:

```sh
uv sync
```

Run with the sample inputs:

```sh
uv run python -m src
```

For the interactive menu:

```sh
uv run python -m src.interactive
```

Choose **Start** to enter prompts; press **Esc** at the prompt or enter
`:menu` to return to the main menu. **Customize** changes the display name,
ASCII robot, or display mode, and **Exit** quits. Pretty and compact JSON modes
show the generated function call. Answer-only mode executes one of the
supported functions and displays its return value. The model may choose an
incorrect function or arguments, especially for ambiguous or unusual prompts,
so treat the answer as a demonstration rather than a guarantee of accuracy.
Generation and execution errors are reported to standard error; in answer-only
mode, they are also shown with a sad robot. This interactive option does not
change the standard CLI's JSON output or constrained-decoding schema.

The default input files are `data/input/functions_definition.json` and
`data/input/function_calling_tests.json`. The program reads these paths and
reports an error if either file is missing; it does not search alternate
locations. Results are written to `data/output/function_calls.json`; the
output directory is created automatically and is not intended for submission.

Custom paths can be supplied as follows:

```sh
uv run python -m src \
  --functions_definition data/input/functions_definition.json \
  --input data/input/function_calling_tests.json \
  --output data/output/function_calls.json
```

Common development commands:

```sh
make lint
make lint-strict
make run
make run-tests
make run-interactive
make clean
```

The first run may need to download the model. Model and tokenizer files are
managed by the SDK and Hugging Face cache.

## Algorithm explanation

1. The program validates both input files before loading the model. Each
   function definition is represented by Pydantic models.
2. The model receives the user request and descriptions of all available
   functions using the Qwen chat prompt format with the reasoning section
   closed before generation. The decoder uses only the SDK's public `encode`,
   `get_logits_from_input_ids`, and vocabulary-path methods.
3. Fixed JSON text is tokenized directly and checked for an exact byte
   round-trip. For model-selected text, the decoder gets the SDK vocabulary
   path, maps byte-level BPE token IDs to bytes, and evaluates logits only for
   tokens that keep the output prefix valid.
4. The output is generated in a fixed JSON structure. The function name is
   constrained to one of the definitions, parameter names and ordering come
   from that selected definition, and scalar values are constrained to valid
   JSON strings, numbers, integers, or booleans. JSON string escapes and
   incomplete UTF-8 prefixes are handled during decoding.
5. Once generation completes, the program parses the JSON and validates it
   against a Pydantic model with extra fields forbidden. An invalid or
   incomplete result is reported as an error; it is never silently skipped or
   written as a successful result.

This is constrained decoding rather than prompt-only JSON generation: invalid
tokens are excluded before selection, so successful results are parseable JSON
with the required keys and parameter types.

## Design decisions

- Function selection and argument extraction use the LLM's logits; there is no
  keyword-based or hardcoded selection fallback.
- JSON keys, parameter names, and function names are constrained by the loaded
  definitions. The original prompt is copied exactly into the result.
- The current decoder supports required scalar parameters of type `number`,
  `integer`, `string`, and `boolean`. Other parameter types fail with a clear
  error rather than being silently treated as strings.
- Regex arguments use Python syntax without slash delimiters or JavaScript
  flags; for example, `\d+` rather than `/\d+/g`.
- The SDK is included as a local dependency so `uv sync` installs the
  dependencies needed by the supplied model wrapper.
- Model loading, input parsing, generation, validation, and output writing are
  handled at the CLI boundary. On failure, the program prints an error to
  standard error and exits non-zero.

## Performance analysis

Fixed JSON text is tokenized without a model forward pass. For function choice
and argument values, the decoder obtains logits through the SDK's public
method, ranks candidate vocabulary tokens, and validates them against the
schema-valid prefix. This avoids wasting forward passes on deterministic
punctuation and keys, and avoids a separate unconstrained
generation-and-repair pass. String values are limited to 128 bytes, with room
to finish an incomplete UTF-8 sequence, and generation is capped at 2,048 new
tokens to prevent a runaway loop.

JSON validity and scalar type compliance are enforced by the decoder and
Pydantic validation. The supplied 11-prompt evaluation set produced 11
function calls with the expected function names and argument values. The full
run took 34.48 seconds in the current environment, including model loading but
excluding first-time dependency and model downloads. Accuracy and runtime can
vary with the model version and hardware.

## Challenges faced

The small model may produce malformed JSON or choose an invalid function name
without guidance. The decoder addresses this by masking every token that would
break the JSON structure or the selected function's schema. Vocabulary tokens
are byte-level pieces, so the implementation validates byte prefixes rather
than assuming each token is a complete character.

## Testing

Run the deterministic unit tests with:

```sh
make run-tests
```

These tests use a small fake model vocabulary and do not download model
weights. They cover constrained number prefixes, JSON string escapes and
partial UTF-8 sequences, boolean values, final Pydantic validation, and the
requirement that the decoder selects from the defined functions.

For an end-to-end check with the supplied prompts, run `make run`. The first
run may download model weights. Check that the generated
`data/output/function_calls.json` contains one valid function-call object per
input prompt, with the required keys and parameter types.

## Example usage

Given the request:

```text
What is the sum of 40 and 2?
```

and an `fn_add_numbers` definition with numeric `a` and `b` parameters, the
result has this shape:

```json
{
  "prompt": "What is the sum of 40 and 2?",
  "name": "fn_add_numbers",
  "parameters": {
    "a": 40.0,
    "b": 2.0
  }
}
```

## Resources
- Youtube (can´t find the links but was the major resource used to understand and project and how LLM´s and constrained decoding works)
- [Hugging Face Transformers documentation](https://huggingface.co/docs/transformers/)
- [Qwen3 model page](https://huggingface.co/Qwen/Qwen3-0.6B)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [Python `json` module documentation](https://docs.python.org/3/library/json.html)
- [Constrained decoding overview](https://arxiv.org/abs/2307.09702)

AI assistance was used to review the assignment requirements, support learning
about specific features, help implementing the constrained decoder and input/output
validation, create test files, and enrich this documentation. The AI-assisted
implementation was reviewed and tested.