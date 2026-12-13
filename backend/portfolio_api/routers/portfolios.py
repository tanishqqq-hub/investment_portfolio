import logging

import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status
from mysql.connector import MySQLConnection

from portfolio_api.database import get_db
from portfolio_api.recommendation_engine import generate_allocation
from portfolio_api.routers.auth import get_current_user
from portfolio_api.schemas import PortfolioRequest, PortfolioResponse


logger = logging.getLogger(__name__)
router = APIRouter(tags=["portfolios"])


@router.post(
    "/generate-portfolio",
    response_model=PortfolioResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_portfolio(
    profile: PortfolioRequest,
    account: dict[str, object] = Depends(get_current_user),
    connection: MySQLConnection = Depends(get_db),
) -> PortfolioResponse:
    try:
        allocations = generate_allocation(profile)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO user_profiles (
                account_id, age, risk_level, investment_amount,
                investment_type, duration_years, liquidity_need,
                existing_investment
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                account["id"],
                profile.age,
                profile.risk_level,
                profile.investment_amount,
                profile.investment_type,
                profile.duration_years,
                profile.liquidity_need,
                profile.existing_investment,
            ),
        )
        profile_id = cursor.lastrowid
        cursor.executemany(
            """
            INSERT INTO portfolio_allocations (
                profile_id, asset_name, asset_type, allocation_pct
            )
            VALUES (%s, %s, %s, %s)
            """,
            [
                (
                    profile_id,
                    item["asset_name"],
                    item["asset_type"],
                    item["allocation_pct"],
                )
                for item in allocations
            ],
        )
        connection.commit()
        return PortfolioResponse(profile_id=profile_id, portfolio=allocations)
    except mysql.connector.Error as error:
        connection.rollback()
        logger.error("Portfolio generation failed: %s", error.__class__.__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Portfolio generation is unavailable",
        ) from error
    finally:
        cursor.close()


@router.get("/portfolios/{profile_id}", response_model=PortfolioResponse)
def get_portfolio(
    profile_id: int,
    account: dict[str, object] = Depends(get_current_user),
    connection: MySQLConnection = Depends(get_db),
) -> PortfolioResponse:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT profile.id AS profile_id, allocations.asset_name,
                   allocations.asset_type, allocations.allocation_pct
            FROM user_profiles AS profile
            JOIN portfolio_allocations AS allocations
              ON allocations.profile_id = profile.id
            WHERE profile.id=%s AND profile.account_id=%s
            ORDER BY allocations.allocation_pct DESC, allocations.asset_name
            """,
            (profile_id, account["id"]),
        )
        rows = cursor.fetchall()
        if not rows:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portfolio not found")
        return PortfolioResponse(
            profile_id=profile_id,
            portfolio=[
                {
                    "asset_name": row["asset_name"],
                    "asset_type": row["asset_type"],
                    "allocation_pct": row["allocation_pct"],
                }
                for row in rows
            ],
        )
    except mysql.connector.Error as error:
        logger.error("Portfolio lookup failed: %s", error.__class__.__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Portfolio lookup is unavailable",
        ) from error
    finally:
        cursor.close()
