import pytest

from portfolio_api.settings import Settings, get_settings


def test_non_local_database_requires_a_trusted_ca() -> None:
    settings = Settings(
        app_env="development",
        jwt_secret_key="test-only-signing-key-that-is-not-used-outside-tests",
        jwt_access_token_minutes=30,
        db_host="tidb.example.com",
        db_port=4000,
        db_user="portfolio",
        db_password="test-password",
        db_name="investmentportfolio",
        db_ssl_ca="",
        cors_origins=("http://localhost:5173",),
        allowed_hosts=("localhost",),
    )

    with pytest.raises(RuntimeError, match="DB_SSL_CA"):
        settings.validate()


def test_render_hostname_is_used_for_production_host_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-only-signing-key-that-is-not-used-outside-tests")
    monkeypatch.setenv("DB_HOST", "tidb.example.com")
    monkeypatch.setenv("DB_SSL_CA", "/etc/ssl/certs/ca-certificates.crt")
    monkeypatch.setenv("CORS_ORIGINS", "https://portfolio-ui.onrender.com")
    monkeypatch.setenv("RENDER_EXTERNAL_HOSTNAME", "portfolio-api.onrender.com")
    monkeypatch.setenv("ALLOWED_HOSTS", "")
    get_settings.cache_clear()
    try:
        settings = get_settings()

        assert settings.allowed_hosts == ("portfolio-api.onrender.com",)
        settings.validate()
    finally:
        get_settings.cache_clear()
