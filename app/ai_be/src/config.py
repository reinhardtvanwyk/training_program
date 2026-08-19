import os
from pathlib import Path

_DEFAULT_KNOWLEDGE_PATH = Path(__file__).resolve().parent.parent / "knowledge"
_VALID_SOURCE_TYPES = {"local"}


def get_knowledge_base_path() -> Path:
    raw = os.environ.get("KNOWLEDGE_BASE_PATH")
    return Path(raw).resolve() if raw else _DEFAULT_KNOWLEDGE_PATH


def get_knowledge_source_type() -> str:
    value = os.environ.get("KNOWLEDGE_SOURCE_TYPE", "local")
    if value not in _VALID_SOURCE_TYPES:
        raise ValueError(
            f"Invalid KNOWLEDGE_SOURCE_TYPE={value!r}. Supported values: {sorted(_VALID_SOURCE_TYPES)}"
        )
    return value
