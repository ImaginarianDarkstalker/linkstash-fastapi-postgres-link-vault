"""App configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime config pulled from the environment (or a .env file).

    Required env vars:
        DATABASE_URL  -- postgres:// connection string
        SECRET_KEY    -- random string used to sign JWTs

    Optional:
        ACCESS_TOKEN_EXPIRE_MINUTES  (default 60)
        ALGORITHM                    (default HS256)
        APP_ENV                      (default development)
    """

    database_url: str = "postgresql://linkstash:linkstash@localhost:5432/linkstash"
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    app_env: str = "development"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
