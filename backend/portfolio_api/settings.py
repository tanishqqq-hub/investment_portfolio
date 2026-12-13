import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    app_env: str
    jwt_secret_key: str
    jwt_access_token_minutes: int
    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    db_ssl_ca: str
    cors_origins: tuple[str, ...]
    allowed_hosts: tuple[str, ...]

    def validate(self) -> None:
        if self.app_env not in {"development", "test", "production"}:
            raise RuntimeError("APP_ENV must be development, test, or production")
        if len(self.jwt_secret_key) < 32:
            raise RuntimeError("JWT_SECRET_KEY must contain at least 32 characters")
        if not 1 <= self.jwt_access_token_minutes <= 1440:
            raise RuntimeError("JWT_ACCESS_TOKEN_MINUTES must be between 1 and 1440")
        if self.db_host not in {"localhost", "127.0.0.1", "db"} and not self.db_ssl_ca:
            raise RuntimeError(
                "DB_SSL_CA is required when connecting to a non-local database"
            )
        if self.app_env == "production":
            if self.jwt_secret_key.startswith("local-only-"):
                raise RuntimeError("Replace the local JWT_SECRET_KEY before production")
            if not self.db_ssl_ca:
                raise RuntimeError("DB_SSL_CA is required in production")
            if not self.cors_origins or "*" in self.cors_origins:
                raise RuntimeError("Production CORS_ORIGINS must be an explicit allowlist")
            if not self.allowed_hosts or "*" in self.allowed_hosts:
                raise RuntimeError("Production ALLOWED_HOSTS must be an explicit allowlist")


@lru_cache
def get_settings() -> Settings:
    app_env = os.getenv("APP_ENV", "development").strip().lower()
    render_hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME", "").strip()
    configured_hosts = tuple(
        value.strip()
        for value in os.getenv("ALLOWED_HOSTS", "").split(",")
        if value.strip()
    )
    if configured_hosts:
        allowed_hosts = tuple(dict.fromkeys((*configured_hosts, render_hostname)))
        allowed_hosts = tuple(host for host in allowed_hosts if host)
    elif render_hostname:
        allowed_hosts = (render_hostname,)
    elif app_env == "production":
        allowed_hosts = ()
    else:
        allowed_hosts = ("localhost", "127.0.0.1", "testserver", "api", "web")

    return Settings(
        app_env=app_env,
        jwt_secret_key=os.getenv("JWT_SECRET_KEY", ""),
        jwt_access_token_minutes=int(os.getenv("JWT_ACCESS_TOKEN_MINUTES", "30")),
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=int(os.getenv("DB_PORT", "3306")),
        db_user=os.getenv("DB_USER", "portfolio_app"),
        db_password=os.getenv("DB_PASSWORD", ""),
        db_name=os.getenv("DB_NAME", "investment_engine"),
        db_ssl_ca=os.getenv("DB_SSL_CA", ""),
        cors_origins=tuple(
            value.strip()
            for value in os.getenv(
                "CORS_ORIGINS", "http://localhost:5173,http://localhost:8080"
            ).split(",")
            if value.strip()
        ),
        allowed_hosts=allowed_hosts,
    )
