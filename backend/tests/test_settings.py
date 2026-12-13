import pytest

from portfolio_api.settings import Settings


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
