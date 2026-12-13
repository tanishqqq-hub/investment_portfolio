from collections.abc import Callable
from decimal import Decimal

from fastapi.testclient import TestClient


def test_generation_requires_authentication(client: TestClient) -> None:
    response = client.post(
        "/api/generate-portfolio",
        json={
            "age": 30,
            "risk_level": "medium",
            "investment_amount": 10000,
            "investment_type": "monthly",
            "duration_years": 5,
            "liquidity_need": "low",
            "existing_investment": "none",
        },
    )

    assert response.status_code == 401


def test_generation_persists_and_reads_back_an_owned_portfolio(
    client: TestClient,
    registered_user: dict[str, object],
    access_token: str,
    create_user: Callable[..., dict[str, object]],
) -> None:
    headers = {"Authorization": f"Bearer {access_token}"}
    generation = client.post(
        "/api/generate-portfolio",
        headers=headers,
        json={
            "age": 30,
            "risk_level": "medium",
            "investment_amount": 10000,
            "investment_type": "monthly",
            "duration_years": 5,
            "liquidity_need": "low",
            "existing_investment": "none",
        },
    )
    assert generation.status_code == 201
    generated = generation.json()
    assert all(
        isinstance(item["allocation_pct"], (int, float))
        for item in generated["portfolio"]
    )

    readback = client.get(
        f"/api/portfolios/{generated['profile_id']}",
        headers=headers,
    )
    assert readback.status_code == 200
    assert readback.json()["profile_id"] == generated["profile_id"]

    def normalized_allocations(
        items: list[dict[str, object]],
    ) -> list[tuple[str, str, Decimal]]:
        return sorted(
            (
                item["asset_name"],
                item["asset_type"],
                Decimal(str(item["allocation_pct"])),
            )
            for item in items
        )

    assert normalized_allocations(
        readback.json()["portfolio"]
    ) == normalized_allocations(generated["portfolio"])
    assert sum(
        (Decimal(str(item["allocation_pct"])) for item in readback.json()["portfolio"]),
        Decimal("0"),
    ) == Decimal("100.00")

    another_user = create_user(name="Different Investor", age=34)
    other_token = client.post(
        "/api/login",
        json={
            "email": another_user["email"],
            "password": another_user["password"],
        },
    ).json()["accessToken"]
    hidden_portfolio = client.get(
        f"/api/portfolios/{generated['profile_id']}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert hidden_portfolio.status_code == 404
