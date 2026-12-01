import pytest
from pydantic import ValidationError

from fundrive.config import Settings


def test_defaults_to_local() -> None:
    assert Settings().is_local


def test_rejects_unknown_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FUNDRIVE_ENV", "staging")
    with pytest.raises(ValidationError):
        Settings()


def test_deployed_environment_is_not_local(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FUNDRIVE_ENV", "prod")
    assert not Settings().is_local
