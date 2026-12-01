from collections.abc import Iterator

import pytest

from fundrive.config import get_settings


@pytest.fixture(autouse=True)
def _local_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Every test starts from a clean, local configuration."""
    monkeypatch.setenv("FUNDRIVE_ENV", "local")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
