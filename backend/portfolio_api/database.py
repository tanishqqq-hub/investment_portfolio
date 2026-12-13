import logging
from collections.abc import Generator

import mysql.connector
from fastapi import Depends, HTTPException
from mysql.connector import MySQLConnection

from portfolio_api.settings import get_settings


logger = logging.getLogger(__name__)


class DatabaseUnavailable(Exception):
    pass


def open_connection() -> MySQLConnection:
    settings = get_settings()
    settings.validate()
    if not settings.db_password:
        raise DatabaseUnavailable("Database credentials are not configured")

    connection_args = {
        "host": settings.db_host,
        "port": settings.db_port,
        "user": settings.db_user,
        "password": settings.db_password,
        "database": settings.db_name,
        "connection_timeout": 5,
    }
    if settings.db_ssl_ca:
        connection_args.update(
            ssl_ca=settings.db_ssl_ca,
            ssl_verify_cert=True,
            ssl_verify_identity=True,
        )
    else:
        connection_args.update(
            ssl_disabled=False,
            ssl_verify_cert=False,
            ssl_verify_identity=False,
        )

    try:
        return mysql.connector.connect(**connection_args)
    except mysql.connector.Error as error:
        logger.error("Database connection failed: %s", error.__class__.__name__)
        raise DatabaseUnavailable from error


def get_db() -> Generator[MySQLConnection, None, None]:
    try:
        connection = open_connection()
    except DatabaseUnavailable as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    try:
        yield connection
    finally:
        connection.close()
