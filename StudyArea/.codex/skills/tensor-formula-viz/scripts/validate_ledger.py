#!/usr/bin/env python3
"""Validate the semantic ledger used by tensor-formula-viz.

This checks graph closure and required semantic fields. It deliberately does not
claim that symbolic shapes or the rendered mathematics are correct.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


ALLOWED_KINDS = {
    "value",
    "score",
    "probability",
    "index",
    "mask",
    "permutation",
    "count",
    "shape",
}
ALLOWED_MODES = {"quick", "publication"}
SOURCE_PRODUCERS = {"input", "parameter", "constant"}
TERMINAL_CONSUMERS = {"output"}


class LedgerError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise LedgerError(message)


def require_string(value: Any, path: str) -> str:
    require(isinstance(value, str) and value.strip() != "", f"{path} must be a non-empty string")
    return value


def validate_shape(value: Any, path: str) -> list[str | int]:
    require(isinstance(value, list) and value, f"{path} must be a non-empty list")
    for index, dim in enumerate(value):
        valid = (isinstance(dim, int) and dim > 0) or (isinstance(dim, str) and dim.strip() != "")
        require(valid, f"{path}[{index}] must be a positive integer or non-empty symbolic dimension")
    return value


def validate_axis_list(value: Any, path: str) -> list[str]:
    require(isinstance(value, list), f"{path} must be a list")
    result: list[str] = []
    for index, axis in enumerate(value):
        result.append(require_string(axis, f"{path}[{index}]"))
    require(len(result) == len(set(result)), f"{path} contains duplicate axes")
    return result


def validate_ledger(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "ledger root must be a JSON object")
    require(data.get("schema_version") == 1, "schema_version must be 1")
    subject = require_string(data.get("subject"), "subject")
    language = require_string(data.get("language"), "language")
    mode = require_string(data.get("mode"), "mode")
    require(mode in ALLOWED_MODES, f"mode must be one of {sorted(ALLOWED_MODES)}")

    assumptions = data.get("assumptions")
    require(isinstance(assumptions, list), "assumptions must be a list")
    for index, assumption in enumerate(assumptions):
        require_string(assumption, f"assumptions[{index}]")

    tensors = data.get("tensors")
    operations = data.get("operations")
    require(isinstance(tensors, list) and tensors, "tensors must be a non-empty list")
    require(isinstance(operations, list) and operations, "operations must be a non-empty list")

    tensor_by_name: dict[str, dict[str, Any]] = {}
    for index, tensor in enumerate(tensors):
        path = f"tensors[{index}]"
        require(isinstance(tensor, dict), f"{path} must be an object")
        name = require_string(tensor.get("name"), f"{path}.name")
        require(name not in tensor_by_name, f"duplicate tensor name: {name}")
        kind = require_string(tensor.get("kind"), f"{path}.kind")
        require(kind in ALLOWED_KINDS, f"{path}.kind must be one of {sorted(ALLOWED_KINDS)}")
        require_string(tensor.get("dtype"), f"{path}.dtype")
        require_string(tensor.get("domain"), f"{path}.domain")
        global_shape = validate_shape(tensor.get("global_shape"), f"{path}.global_shape")

        local_shape = tensor.get("local_shape")
        if local_shape is not None:
            local_shape = validate_shape(local_shape, f"{path}.local_shape")
            require(
                len(local_shape) == len(global_shape),
                f"{path}.local_shape must have the same rank as global_shape",
            )

        axes = tensor.get("axes")
        require(isinstance(axes, list), f"{path}.axes must be a list")
        require(len(axes) == len(global_shape), f"{path}.axes length must match global_shape rank")
        axis_names: list[str] = []
        for axis_index, axis in enumerate(axes):
            axis_path = f"{path}.axes[{axis_index}]"
            require(isinstance(axis, dict), f"{axis_path} must be an object")
            axis_names.append(require_string(axis.get("name"), f"{axis_path}.name"))
            require_string(axis.get("meaning"), f"{axis_path}.meaning")
        require(len(axis_names) == len(set(axis_names)), f"{path}.axes contains duplicate names")

        require_string(tensor.get("producer"), f"{path}.producer")
        consumers = tensor.get("consumers")
        require(isinstance(consumers, list) and consumers, f"{path}.consumers must be a non-empty list")
        for consumer_index, consumer in enumerate(consumers):
            require_string(consumer, f"{path}.consumers[{consumer_index}]")
        tensor_by_name[name] = tensor

    operation_by_id: dict[str, dict[str, Any]] = {}
    for index, operation in enumerate(operations):
        path = f"operations[{index}]"
        require(isinstance(operation, dict), f"{path} must be an object")
        operation_id = require_string(operation.get("id"), f"{path}.id")
        require(operation_id not in operation_by_id, f"duplicate operation id: {operation_id}")
        require_string(operation.get("type"), f"{path}.type")
        for field in ("inputs", "outputs"):
            names = operation.get(field)
            require(isinstance(names, list) and names, f"{path}.{field} must be a non-empty list")
            for name_index, name in enumerate(names):
                tensor_name = require_string(name, f"{path}.{field}[{name_index}]")
                require(tensor_name in tensor_by_name, f"{path}.{field} references unknown tensor {tensor_name}")
        for field in ("contracted_axes", "broadcast_axes", "reduced_axes"):
            validate_axis_list(operation.get(field), f"{path}.{field}")
        if "notes" in operation:
            require_string(operation["notes"], f"{path}.notes")
        operation_by_id[operation_id] = operation

    operation_ids = set(operation_by_id)
    for name, tensor in tensor_by_name.items():
        producer = tensor["producer"]
        if producer not in SOURCE_PRODUCERS:
            require(producer in operation_ids, f"tensor {name} has unknown producer {producer}")
        for consumer in tensor["consumers"]:
            if consumer not in TERMINAL_CONSUMERS:
                require(consumer in operation_ids, f"tensor {name} has unknown consumer {consumer}")

    for operation_id, operation in operation_by_id.items():
        for output_name in operation["outputs"]:
            require(
                tensor_by_name[output_name]["producer"] == operation_id,
                f"tensor {output_name} must name {operation_id} as its producer",
            )
        for input_name in operation["inputs"]:
            require(
                operation_id in tensor_by_name[input_name]["consumers"],
                f"tensor {input_name} must name {operation_id} as a consumer",
            )

    return {
        "status": "ok",
        "subject": subject,
        "language": language,
        "mode": mode,
        "tensor_count": len(tensor_by_name),
        "operation_count": len(operation_by_id),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path, help="Path to a tensor visualization ledger JSON file")
    args = parser.parse_args()

    try:
        with args.ledger.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        result = validate_ledger(data)
    except (OSError, json.JSONDecodeError, LedgerError) as exc:
        print(f"ledger validation failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
