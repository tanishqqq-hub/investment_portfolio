from collections import defaultdict
from decimal import Decimal, ROUND_FLOOR
from typing import TypedDict

from portfolio_api.schemas import PortfolioRequest


class Allocation(TypedDict):
    asset_name: str
    asset_type: str
    allocation_pct: Decimal


BASE_ALLOCATIONS = {
    "low": {"equity": 15, "debt": 50, "gold": 20, "safe": 15, "crypto": 0},
    "medium": {"equity": 50, "debt": 30, "gold": 10, "safe": 10, "crypto": 0},
    "high": {"equity": 65, "debt": 15, "gold": 5, "safe": 5, "crypto": 10},
}

DURATION_ADJUSTMENTS = (
    (3, -15),
    (5, 0),
    (8, 10),
    (100, 15),
)

EXISTING_HOLDING_CAPS = {
    "equity": Decimal("70"),
    "debt": Decimal("50"),
    "gold": Decimal("20"),
    "crypto": Decimal("5"),
}

ASSETS = {
    "monthly": {
        "equity": ("Equity Mutual Fund", "Equity ETF", "Direct Stocks"),
        "debt": ("Debt Mutual Fund", "Government Bonds"),
        "gold": ("Gold ETF",),
        "safe": ("Liquid Mutual Fund", "Savings Account"),
        "crypto": ("Cryptocurrency",),
    },
    "lumpsum": {
        "equity": ("Equity Mutual Fund", "Equity ETF", "Direct Stocks"),
        "debt": (
            "Fixed Deposit",
            "Debt Mutual Fund",
            "Government Bonds",
            "Post Office Schemes",
        ),
        "gold": ("Physical Gold",),
        "safe": ("Liquid Mutual Fund", "Savings Account"),
        "crypto": ("Cryptocurrency",),
    },
}

CRYPTO_RISKS = {"high"}
ILLIQUID_ASSETS = {"Fixed Deposit", "Government Bonds", "Post Office Schemes"}
MINIMUM_INVESTMENT = {"monthly": Decimal("100"), "lumpsum": Decimal("5000")}


def _apply_existing_holding_cap(
    weights: dict[str, Decimal], existing_investment: str
) -> dict[str, Decimal]:
    if existing_investment == "none":
        return weights

    cap = EXISTING_HOLDING_CAPS.get(existing_investment)
    current = weights.get(existing_investment, Decimal("0"))
    if cap is None or current <= cap:
        return weights

    excess = current - cap
    weights[existing_investment] = cap
    eligible = {
        category: weight
        for category, weight in weights.items()
        if category != existing_investment and weight > 0
    }
    total_eligible = sum(eligible.values(), Decimal("0"))
    if total_eligible == 0:
        raise ValueError("Existing holding limits leave no eligible allocation")

    for category, weight in eligible.items():
        weights[category] += excess * weight / total_eligible
    return weights


def _split_to_basis_points(
    weights: dict[str, Decimal], assets: dict[str, tuple[str, ...]]
) -> list[Allocation]:
    raw: list[tuple[str, str, Decimal]] = []
    for category, weight in weights.items():
        names = assets[category]
        if weight <= 0 or not names:
            continue
        per_asset = weight / len(names)
        raw.extend((name, category, per_asset) for name in names)

    if not raw:
        raise ValueError("No eligible assets are available for this profile")

    basis_point_values = [
        int((weight * 100).to_integral_value(rounding=ROUND_FLOOR))
        for _, _, weight in raw
    ]
    remaining = 10000 - sum(basis_point_values)
    order = sorted(
        range(len(raw)),
        key=lambda index: (-(raw[index][2] * 100 - basis_point_values[index]), index),
    )
    for index in order[:remaining]:
        basis_point_values[index] += 1

    return [
        {
            "asset_name": name,
            "asset_type": category,
            "allocation_pct": Decimal(basis_points) / Decimal("100"),
        }
        for (name, category, _), basis_points in zip(raw, basis_point_values)
        if basis_points > 0
    ]


def generate_allocation(profile: PortfolioRequest) -> list[Allocation]:
    if profile.investment_amount < MINIMUM_INVESTMENT[profile.investment_type]:
        minimum = MINIMUM_INVESTMENT[profile.investment_type]
        raise ValueError(
            f"{profile.investment_type.title()} investments must be at least {minimum} INR"
        )

    weights = {
        category: Decimal(value)
        for category, value in BASE_ALLOCATIONS[profile.risk_level].items()
    }
    equity_adjustment = next(
        adjustment
        for upper_years, adjustment in DURATION_ADJUSTMENTS
        if profile.duration_years <= upper_years
    )
    weights["equity"] += Decimal(equity_adjustment)
    weights["debt"] -= Decimal(equity_adjustment)

    if profile.liquidity_need == "medium":
        weights["debt"] -= Decimal("5")
        weights["safe"] += Decimal("5")

    weights = _apply_existing_holding_cap(weights, profile.existing_investment)

    eligible_assets = dict(ASSETS[profile.investment_type])
    if profile.risk_level not in CRYPTO_RISKS:
        weights["crypto"] = Decimal("0")
    if profile.liquidity_need == "high":
        eligible_assets["debt"] = tuple(
            name
            for name in eligible_assets["debt"]
            if name not in ILLIQUID_ASSETS
        )

    eligible_weights = {
        category: weight
        for category, weight in weights.items()
        if eligible_assets.get(category) and weight > 0
    }
    total_weight = sum(eligible_weights.values(), Decimal("0"))
    if total_weight <= 0:
        raise ValueError("No allocation can be generated for this profile")

    normalized_weights = {
        category: weight * Decimal("100") / total_weight
        for category, weight in eligible_weights.items()
    }
    return _split_to_basis_points(normalized_weights, eligible_assets)
