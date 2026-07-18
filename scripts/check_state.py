#!/usr/bin/env python3

import json
import sys
from pathlib import Path
from typing import Any


VALID_STATUSES = {
    "PENDING",
    "RUNNING",
    "RETRY",
    "DONE",
    "NEEDS_HUMAN",
    "BLOCKED",
    "MAX_ITERATIONS",
    "FAILED",
    "CANCELLED",
}

TERMINAL_STATUSES = {
    "DONE",
    "MAX_ITERATIONS",
    "FAILED",
    "CANCELLED",
}


def fail(message: str, code: int = 1) -> None:
    print(
        json.dumps(
            {
                "valid": False,
                "decision": "INVALID_STATE",
                "error": message,
            },
            indent=2,
        )
    )
    raise SystemExit(code)


def load_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        fail(f"State file does not exist: {path}")

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON: {exc}")

    if not isinstance(data, dict):
        fail("The state root must be a JSON object")

    return data


def criterion_has_evidence(criterion: dict[str, Any]) -> bool:
    evidence = criterion.get("evidence")

    if not isinstance(evidence, dict):
        return False

    source = evidence.get("source")
    result = evidence.get("result")

    return bool(source and result)


def validate_state(state: dict[str, Any]) -> dict[str, Any]:
    status = state.get("status")

    if status not in VALID_STATUSES:
        fail(f"Invalid or missing status: {status!r}")

    iteration = state.get("iteration")
    max_iterations = state.get("max_iterations")

    if not isinstance(iteration, int) or iteration < 0:
        fail("iteration must be a non-negative integer")

    if not isinstance(max_iterations, int) or max_iterations < 1:
        fail("max_iterations must be a positive integer")

    criteria = state.get("criteria")

    if not isinstance(criteria, list) or not criteria:
        fail("criteria must be a non-empty array")

    required = []
    failed_required = []
    missing_evidence = []

    seen_ids = set()

    for index, criterion in enumerate(criteria):
        if not isinstance(criterion, dict):
            fail(f"Criterion at index {index} must be an object")

        criterion_id = criterion.get("id")

        if not criterion_id:
            fail(f"Criterion at index {index} has no id")

        if criterion_id in seen_ids:
            fail(f"Duplicate criterion id: {criterion_id}")

        seen_ids.add(criterion_id)

        if criterion.get("required", True):
            required.append(criterion_id)

            if criterion.get("passed") is not True:
                failed_required.append(criterion_id)

            if (
                criterion.get("passed") is True
                and not criterion_has_evidence(criterion)
            ):
                missing_evidence.append(criterion_id)

    all_required_passed = (
        len(failed_required) == 0
        and len(missing_evidence) == 0
    )

    effective_decision = status
    warnings = []

    if status == "DONE" and not all_required_passed:
        effective_decision = "INVALID_DONE"
        warnings.append(
            "DONE is invalid because required criteria are failing "
            "or missing evidence."
        )

    if iteration >= max_iterations and status not in TERMINAL_STATUSES:
        effective_decision = "MAX_ITERATIONS"
        warnings.append(
            "The iteration limit has been reached."
        )

    stagnant = state.get("stagnant_iterations", 0)
    max_stagnant = state.get("max_stagnant_iterations", 3)

    if (
        isinstance(stagnant, int)
        and isinstance(max_stagnant, int)
        and stagnant >= max_stagnant
        and status not in TERMINAL_STATUSES
    ):
        effective_decision = "NEEDS_HUMAN"
        warnings.append(
            "The stagnation limit has been reached."
        )

    return {
        "valid": effective_decision != "INVALID_DONE",
        "stored_status": status,
        "decision": effective_decision,
        "iteration": iteration,
        "max_iterations": max_iterations,
        "required_criteria": required,
        "failed_required_criteria": failed_required,
        "criteria_missing_evidence": missing_evidence,
        "all_required_criteria_passed": all_required_passed,
        "warnings": warnings,
    }


def main() -> None:
    if len(sys.argv) != 2:
        print(
            f"Usage: {Path(sys.argv[0]).name} "
            "/path/to/.loopforge/task/state.json",
            file=sys.stderr,
        )
        raise SystemExit(2)

    path = Path(sys.argv[1]).expanduser().resolve()
    state = load_state(path)
    result = validate_state(state)

    print(json.dumps(result, indent=2))

    if not result["valid"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
