from fastapi.testclient import TestClient


def test_signup_and_login_never_return_password_hash(
    client: TestClient,
    registered_user: dict[str, object],
) -> None:
    response = client.post(
        "/api/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200
    assert response.json()["tokenType"] == "bearer"
    assert response.json()["expiresIn"] > 0
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_duplicate_registration_and_invalid_password_are_rejected(
    client: TestClient,
    registered_user: dict[str, object],
) -> None:
    duplicate = client.post(
        "/api/signup",
        json={
            "name": "Test Investor",
            "email": registered_user["email"],
            "password": "Test-only!Password123",
            "age": 30,
        },
    )
    invalid_login = client.post(
        "/api/login",
        json={
            "email": registered_user["email"],
            "password": "Wrong-password123!",
        },
    )

    assert duplicate.status_code == 409
    assert invalid_login.status_code == 401
