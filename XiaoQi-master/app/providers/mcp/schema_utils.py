"""Utilities to convert MCP JSON schemas into Pydantic models."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Type

from pydantic import BaseModel, Field, create_model


def json_type_to_annotation(schema: Dict[str, Any]) -> Any:
    """Translate simple JSON schema types into Python annotations."""
    schema_type = schema.get("type", "string")
    if schema_type == "string":
        return str
    if schema_type == "integer":
        return int
    if schema_type == "number":
        return float
    if schema_type == "boolean":
        return bool
    if schema_type == "array":
        item_schema = schema.get("items", {"type": "string"})
        return List[json_type_to_annotation(item_schema)]
    if schema_type == "object":
        return Dict[str, Any]
    return Any


def build_args_model(tool_name: str, schema: Optional[Dict[str, Any]]) -> Type[BaseModel]:
    """Convert a JSON schema description into a Pydantic model."""
    schema = schema or {"type": "object", "properties": {}}
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))

    fields: Dict[str, Tuple[Any, Any]] = {}
    for prop_name, prop_schema in properties.items():
        annotation = json_type_to_annotation(prop_schema)
        field_info = Field(
            default=prop_schema.get("default", None),
            description=prop_schema.get("description", ""),
        )

        if prop_name in required:
            field_info.default = ...
            fields[prop_name] = (annotation, field_info)
        else:
            fields[prop_name] = (Optional[annotation], field_info)

    model_name = "".join(part.capitalize() for part in tool_name.split("_")) or "Args"
    if not fields:
        # Ensure we still return a model with no fields rather than failing creation.
        return create_model(model_name)  # type: ignore[call-overload]

    return create_model(model_name, **fields)  # type: ignore[call-overload]
