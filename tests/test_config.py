import pytest

from src.config import DEFAULT_DATABASE_URL, database_url, normalize_database_url


@pytest.mark.parametrize("prefix", ["postgres://", "postgresql://"])
def test_provider_url_uses_psycopg_driver(prefix):
    url = normalize_database_url(prefix + "u:p@host/db?sslmode=require")
    assert url == "postgresql+psycopg://u:p@host/db?sslmode=require"


def test_other_urls_are_unchanged():
    assert normalize_database_url("sqlite:///./x.db") == "sqlite:///./x.db"


def test_empty_environment_falls_back_to_sqlite(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    assert database_url() == DEFAULT_DATABASE_URL
