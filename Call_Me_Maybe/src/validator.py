"""Pydantic models and builders for function-definition validation."""

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, create_model


class ParameterDefinition(BaseModel):
    """Describe one required scalar parameter for a callable function."""

    model_config = ConfigDict(extra="ignore")

    type: Literal["number", "integer", "string", "boolean"]
    description: str = ""


class FunctionDefinition(BaseModel):
    """Validate one function and its required input parameters."""

    model_config = ConfigDict(extra="ignore")

    name: str
    description: str = ""
    parameters: dict[str, ParameterDefinition] = Field(default_factory=dict)


def get_python_type(type_str: str) -> type[Any]:
    """Map a supported JSON parameter type to its Python representation."""
    mapping: dict[str, type[Any]] = {
        "number": float,
        "integer": int,
        "string": str,
        "boolean": bool,
    }
    try:
        return mapping[type_str]
    except KeyError as error:
        raise ValueError(
            f"Unsupported parameter type {type_str!r}; expected one of "
            "number, integer, string, or boolean."
        ) from error


def build_dynamic_function_model(
    function_def: dict[str, Any],
) -> type[BaseModel]:
    """Build a strict Pydantic result model from a function definition."""
    definition = FunctionDefinition.model_validate(function_def)
    fields: dict[str, Any] = {}
    for parameter_name, parameter in definition.parameters.items():
        parameter_type = get_python_type(parameter.type)
        fields[parameter_name] = (
            parameter_type,
            Field(..., description=parameter.description),
        )

    function_name = re.sub(r"\W", "_", definition.name)
    parameters_model = create_model(
        f"{function_name}Parameters",
        __config__=ConfigDict(extra="forbid"),
        **fields,
    )
    return create_model(
        f"{function_name}FunctionCall",
        __config__=ConfigDict(extra="forbid"),
        prompt=(str, Field(..., description="Original user prompt")),
        name=(str, Field(..., description="Selected function name")),
        parameters=(
            parameters_model,
            Field(..., description="Arguments for the selected function"),
        ),
    )
