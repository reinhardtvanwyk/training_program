"""Tests for configurable knowledge base source (FR-001–FR-005, FR-007, NFR-001–NFR-002)."""

from pathlib import Path


# --- FR-001 ---

def test_load_docs_uses_knowledge_base_path_env_var(monkeypatch, tmp_path):
    """FR-001: load_docs() with no explicit path reads KNOWLEDGE_BASE_PATH env var."""
    (tmp_path / "guide.txt").write_text("Training content.")
    monkeypatch.setenv("KNOWLEDGE_BASE_PATH", str(tmp_path))

    from src.agent.knowledge_base import load_docs
    docs = load_docs()

    assert len(docs) == 1
    assert "guide.txt" in docs[0].metadata["source"]


# --- FR-002 ---

def test_load_docs_default_path_when_env_var_absent(monkeypatch):
    """FR-002: When KNOWLEDGE_BASE_PATH is unset, load_docs() uses the default path."""
    monkeypatch.delenv("KNOWLEDGE_BASE_PATH", raising=False)

    from src.config import get_knowledge_base_path
    default = get_knowledge_base_path()

    # Default must point to the knowledge/ directory inside app/ai_be
    assert default.name == "knowledge"
    assert (default.parent / "src").exists(), "Default path should be inside app/ai_be"


# --- FR-002 + NFR-002: deterministic resolution ---

def test_knowledge_base_path_is_absolute_when_env_var_set(monkeypatch, tmp_path):
    """NFR-002: Configured path resolves to the same absolute path regardless of cwd."""
    monkeypatch.setenv("KNOWLEDGE_BASE_PATH", str(tmp_path))

    from src.config import get_knowledge_base_path
    resolved = get_knowledge_base_path()

    assert resolved.is_absolute()
    assert resolved == tmp_path.resolve()


# --- FR-003: invalid KNOWLEDGE_SOURCE_TYPE ---

def test_invalid_knowledge_source_type_raises(monkeypatch):
    """FR-003: An unrecognised KNOWLEDGE_SOURCE_TYPE must raise ValueError."""
    monkeypatch.setenv("KNOWLEDGE_SOURCE_TYPE", "s3")

    import pytest
    from src.config import get_knowledge_source_type
    with pytest.raises(ValueError, match="KNOWLEDGE_SOURCE_TYPE"):
        get_knowledge_source_type()


def test_valid_knowledge_source_type_local_does_not_raise(monkeypatch):
    """FR-003: KNOWLEDGE_SOURCE_TYPE=local is the accepted value and must not raise."""
    monkeypatch.setenv("KNOWLEDGE_SOURCE_TYPE", "local")

    from src.config import get_knowledge_source_type
    assert get_knowledge_source_type() == "local"


def test_knowledge_source_type_defaults_to_local(monkeypatch):
    """FR-003: KNOWLEDGE_SOURCE_TYPE defaults to 'local' when unset."""
    monkeypatch.delenv("KNOWLEDGE_SOURCE_TYPE", raising=False)

    from src.config import get_knowledge_source_type
    assert get_knowledge_source_type() == "local"


# --- FR-005 ---

def test_build_vectorstore_returns_none_when_configured_path_missing(monkeypatch, tmp_path):
    """FR-005: build_vectorstore() returns None (does not crash) when KNOWLEDGE_BASE_PATH
    points to a non-existent directory."""
    missing = tmp_path / "does_not_exist"
    monkeypatch.setenv("KNOWLEDGE_BASE_PATH", str(missing))

    from src.agent.knowledge_base import build_vectorstore
    result = build_vectorstore()

    assert result is None


# --- FR-007 ---

def test_env_example_contains_required_keys():
    """FR-007: .env.example must document KNOWLEDGE_BASE_PATH and KNOWLEDGE_SOURCE_TYPE."""
    env_example = Path(__file__).resolve().parents[3] / ".env.example"
    content = env_example.read_text()

    assert "KNOWLEDGE_BASE_PATH" in content
    assert "KNOWLEDGE_SOURCE_TYPE" in content
