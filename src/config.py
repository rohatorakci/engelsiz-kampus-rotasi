"""Ortam değişkenlerinden okunan ayarlar."""

import os

DEFAULT_DATABASE_URL = "sqlite:///./local.db"


def normalize_database_url(url: str) -> str:
    """Barındırma sağlayıcılarının verdiği adresi psycopg 3 sürücüsüne yönlendirir."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


def database_url() -> str:
    return normalize_database_url(os.getenv("DATABASE_URL") or DEFAULT_DATABASE_URL)


def admin_key() -> str:
    """Boşsa yönetici işlemleri kapalıdır."""
    return os.getenv("ADMIN_KEY", "")
