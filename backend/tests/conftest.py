import os
from collections.abc import Callable, Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

os.environ["APP_ENV"] = "test"
os.environ["JWT_SECRET_KEY"] = "test-only-signing-key-that-is-not-used-outside-tests"
os.environ["DB_HOST"] = os.getenv("TEST_DB_HOST", os.getenv("DB_HOST", "127.0.0.1"))
os.environ["DB_PORT"] = os.getenv("TEST_DB_PORT", os.getenv("DB_PORT", "3307"))
os.environ["DB_USER"] = os.getenv("TEST_DB_USER", os.getenv("DB_USER", "portfolio_app"))
os.environ["DB_NAME"] = os.getenv(
    "TEST_DB_NAME",
    os.getenv("DB_NAME", "investment_engine"),
)
os.environ["DB_PASSWORD"] = os.getenv(
    "TEST_DB_PASSWORD",
    os.getenv("DB_PASSWORD", "test-db-password"),
)

from portfolio_api.database import open_connection
from portfolio_api.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def create_user(
    client: TestClient,
) -> Iterator[Callable[..., dict[str, object]]]:
    user_ids: list[int] = []

    def create(name: str = "Test Investor", age: int = 30) -> dict[str, object]:
        email = f"test-{uuid4().hex}@example.test"
        response = client.post(
            "/api/signup",
            json={
                "name": name,
                "email": email,
                "password": "Test-only!Password123",
                "age": age,
            },
        )
        assert response.status_code == 201
        user = response.json()
        assert "password_hash" not in user
        user_ids.append(user["id"])
        return {
            **user,
            "email": email,
            "password": "Test-only!Password123",
        }

    yield create

    if user_ids:
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.executemany(
                "DELETE FROM users WHERE id=%s",
                [(user_id,) for user_id in user_ids],
            )
            connection.commit()
        finally:
            cursor.close()
            connection.close()


@pytest.fixture
def registered_user(
    create_user: Callable[..., dict[str, object]],
) -> dict[str, object]:
    return create_user()


@pytest.fixture
def access_token(client: TestClient, registered_user: dict[str, object]) -> str:
    response = client.post(
        "/api/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert response.status_code == 200
    return response.json()["accessToken"]
