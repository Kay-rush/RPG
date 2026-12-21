from pathlib import Path
import os
import json


class DataError(Exception):
    """A Data file is missing, unreadble, or wrong."""

def data_dir() -> Path:
    """Returns the data storage folder."""
    override = os.environ.get("RPG_DATA_DIR")
    if override and override.strip():
        return Path(override)
    return Path(__file__).resolve().parent / "data"

def read_json(path):
    """Reads and parse a UTF-8 JSON file."""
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
    
def is_int(value) -> bool:
    """Return True only for real whole numbers (rejecting bool, float and str)."""
    return isinstance(value, int) and not isinstance(value, bool)

def check_entry(label, entry, required, optional=None) -> list:
    return list()

#this is a test that I can change a file in github and still see it in my vscode
