import logging
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import mysql.connector


logger = logging.getLogger(__name__)
app = FastAPI()

allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


def get_connection():
    password = os.getenv("DB_PASSWORD")
    if not password:
        logger.error("DB_PASSWORD is not configured")
        raise HTTPException(status_code=503, detail="Database is unavailable")

    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "portfolio_app"),
            password=password,
            database=os.getenv("DB_NAME", "investment_engine"),
        )
    except (mysql.connector.Error, ValueError):
        logger.exception("Unable to connect to the database")
        raise HTTPException(status_code=503, detail="Database is unavailable")


class UserInput(BaseModel):
    risk_level: Literal["low", "medium", "high"]
    investment_amount: int = Field(gt=0, le=2_147_483_647)
    investment_type: Literal["monthly", "lumpsum"]
    duration_years: int = Field(ge=1, le=100)
    liquidity_need: Literal["low", "medium", "high"]
    existing_investment: Literal["gold", "equity", "debt", "crypto", "none"]


class SignupModel(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    email: str = Field(
        min_length=3,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=8, max_length=128)
    age: int = Field(ge=18, le=100)


class LoginModel(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def readiness():
    conn = get_connection()
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        return {"status": "ready"}
    finally:
        if cursor:
            cursor.close()
        conn.close()


@app.post("/signup")
def signup(user: SignupModel):
    conn = get_connection()
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO users (name, email, password, age)
            VALUES (%s,%s,%s,%s)
            """,
            (user.name, user.email, user.password, user.age)
        )

        conn.commit()
        return {"status": "success"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    except Exception:
        logger.exception("Unable to create account")
        raise HTTPException(status_code=500, detail="Unable to create account")
    finally:
        if cursor:
            cursor.close()
        conn.close()


@app.post("/login")
def login(user: LoginModel):
    conn = get_connection()
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        cursor.execute(
            "SELECT id, password FROM users WHERE email=%s",
            (user.email,)
        )

        db_user = cursor.fetchone()

        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if db_user["password"] != user.password:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        # minimal token for now
        token = f"user-{db_user['id']}-token"
        return {"accessToken": token}
    except HTTPException:
        raise
    except Exception:
        logger.exception("Unable to authenticate account")
        raise HTTPException(status_code=500, detail="Unable to authenticate account")
    finally:
        if cursor:
            cursor.close()
        conn.close()


@app.post("/generate-portfolio")
def generate_portfolio(user: UserInput):
    conn = get_connection()
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            INSERT INTO user_profile
            (risk_level, investment_amount, investment_type, duration_years, liquidity_need, existing_investment)
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            (
                user.risk_level,
                user.investment_amount,
                user.investment_type,
                user.duration_years,
                user.liquidity_need,
                user.existing_investment
            ),
        )

        conn.commit()
        user_id = cursor.lastrowid

        # 2️⃣ get generated portfolio
        cursor.execute(
            """
            SELECT asset_name, asset_type, ROUND(allocation_pct,2) AS allocation_pct
            FROM final_portfolio
            WHERE user_id=%s
            ORDER BY allocation_pct DESC
            """,
            (user_id,),
        )

        portfolio = cursor.fetchall()
        return {
            "user_id": user_id,
            "portfolio": portfolio
        }
    except Exception:
        logger.exception("Unable to generate portfolio")
        raise HTTPException(status_code=500, detail="Unable to generate portfolio")
    finally:
        if cursor:
            cursor.close()
        conn.close()