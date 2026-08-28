"""Settings, loaded once at import.

DATABASE_URL is deliberately excluded from the .env file path.  In an earlier
project a script picked up a shared .env and wrote to the live database; the
fix that stuck was making the connection string impossible to inherit by
accident.  It must be set explicitly in the environment of whoever is running
the process, and the same goes for the key that decrypts addon credentials.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Keys that must come from the real environment, never from a file on disk.
NEVER_FROM_FILE = frozenset({"DATABASE_URL", "ATELIER_SECRET_KEY"})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="", extra="ignore", case_sensitive=False
    )

    app_name: str = "atelier"
    app_debug: bool = False
    api_prefix: str = "/api/v1"

    database_url: str = "postgresql+asyncpg://atelier:atelier@localhost:5432/atelier"
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # Signs access/refresh tokens and, via HKDF, wraps addon credentials at rest.
    atelier_secret_key: str = "dev-only-change-me"

    access_token_ttl_seconds: int = 15 * 60
    refresh_token_ttl_seconds: int = 30 * 24 * 3600

    # A vault unlock lives in RAM for at most this long, and the ceiling is not
    # configurable on purpose - see app/services/vault_sessions.py.
    unlock_default_ttl_seconds: int = 600

    # Addon discovery.  Both are off by default: dropping a .py file into a
    # watched directory is remote code execution, so it must be opted into.
    atelier_addon_path: str = ""
    atelier_addon_dir_enabled: bool = False
    data_dir: Path = Path.home() / ".atelier"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached so importing this module stays cheap and settings stay stable."""
    return Settings()


settings = get_settings()
