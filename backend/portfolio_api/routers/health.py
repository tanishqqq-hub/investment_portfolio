from fastapi import APIRouter, Depends
from mysql.connector import MySQLConnection

from portfolio_api.database import get_db


router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def readiness(connection: MySQLConnection = Depends(get_db)) -> dict[str, str]:
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT 1 FROM schema_migrations LIMIT 1")
        cursor.fetchone()
        return {"status": "ready"}
    finally:
        cursor.close()
