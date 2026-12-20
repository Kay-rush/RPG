"""Shared JSON loading and validation helpers for the RPG engine."""

import json
import os
from pathlib import Path

TYPE_NAMES = {
    int: "a whole number",
    str: "text",
    list: "a list",
    dict: "an object",
}


class DataError(Exception):
    """A data file is missing, unreadable, or wrong."""


def data_dir():
    """Return the RPG_DATA_DIR override if set, otherwise the local data folder."""
    override = os.environ.get("RPG_DATA_DIR")
    if override and override.strip():
        return Path(override)
    return Path(__file__).resolve().parent / "data"


def read_json(path):
    """Read and parse a UTF-8 (with optional BOM) JSON file."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise DataError(f"Data file not found: {path}") from None
    except OSError as error:
        raise DataError(f"Could not read {path.name}: {error}") from None

    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise DataError(
            f"{path.name} is not valid JSON "
            f"(line {error.lineno}, column {error.colno}): {error.msg}"
        ) from None


def is_int(value):
    """Return True only for real whole numbers (rejecting bool, float, and str)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _matches_type(value, expected_type):
    if expected_type is int:
        return is_int(value)
    return isinstance(value, expected_type)


def check_entry(label, entry, required, optional=None, minimums=None):
    """Validate one dictionary entry and return a list of problem messages."""
    optional = optional or {}
    minimums = minimums or {}
    problems = []

    if not isinstance(entry, dict):
        problems.append(f"{label}: must be an object")
        return problems

    for field, expected_type in required.items():
        if field not in entry:
            problems.append(f"{label}: missing field '{field}'")
            continue
        value = entry[field]
        if not _matches_type(value, expected_type):
            type_label = TYPE_NAMES.get(expected_type, expected_type.__name__)
            problems.append(f"{label}: field '{field}' must be {type_label}")
        elif expected_type is str and not value.strip():
            problems.append(f"{label}: field '{field}' must not be empty")
        elif field in minimums and value < minimums[field]:
            problems.append(f"{label}: field '{field}' must be at least {minimums[field]}")

    for field, expected_type in optional.items():
        if field not in entry:
            continue
        value = entry[field]
        if not _matches_type(value, expected_type):
            type_label = TYPE_NAMES.get(expected_type, expected_type.__name__)
            problems.append(f"{label}: field '{field}' must be {type_label}")
        elif expected_type is str and not value.strip():
            problems.append(f"{label}: field '{field}' must not be empty")
        elif field in minimums and value < minimums[field]:
            problems.append(f"{label}: field '{field}' must be at least {minimums[field]}")

    allowed = set(required) | set(optional)
    for field in entry:
        if field not in allowed:
            problems.append(f"{label}: unknown field '{field}'")

    return problems


def raise_if_problems(filename, problems):
    """Raise a single DataError listing all collected problems for filename."""
    if not problems:
        return
    count = len(problems)
    word = "problem" if count == 1 else "problems"
    lines = [f"{filename} has {count} {word}:"] + problems
    raise DataError("\n".join(lines))