from decimal import Decimal
from itertools import product

import pytest

from portfolio_api.recommendation_engine import ILLIQUID_ASSETS, generate_allocation
from portfolio_api.schemas import PortfolioRequest


@pytest.mark.parametrize(
    "risk_level,investment_type,liquidity_need,existing_investment,duration_years",
    product(
        ("low", "medium", "high"),
        ("monthly", "lumpsum"),
        ("low", "medium", "high"),
        ("none", "gold", "equity", "debt", "crypto"),
        (1, 5, 10),
    ),
)
def test_all_supported_profiles_produce_normalized_allocations(
    risk_level: str,
    investment_type: str,
    liquidity_need: str,
    existing_investment: str,
    duration_years: int,
) -> None:
    amount = 100 if investment_type == "monthly" else 5000
    profile = PortfolioRequest(
        age=35,
        risk_level=risk_level,
        investment_amount=amount,
        investment_type=investment_type,
        duration_years=duration_years,
        liquidity_need=liquidity_need,
        existing_investment=existing_investment,
    )

    allocations = generate_allocation(profile)

    assert sum(
        (item["allocation_pct"] for item in allocations),
        Decimal("0"),
    ) == Decimal("100.00")
    if risk_level != "high":
        assert all(item["asset_type"] != "crypto" for item in allocations)
    if liquidity_need == "high":
        assert not any(item["asset_name"] in ILLIQUID_ASSETS for item in allocations)


@pytest.mark.parametrize(
    "investment_type,amount",
    [("monthly", 99), ("lumpsum", 4999)],
)
def test_minimum_investment_is_enforced(
    investment_type: str,
    amount: int,
) -> None:
    profile = PortfolioRequest(
        age=35,
        risk_level="medium",
        investment_amount=amount,
        investment_type=investment_type,
        duration_years=5,
        liquidity_need="low",
        existing_investment="none",
    )

    with pytest.raises(ValueError, match="must be at least"):
        generate_allocation(profile)
