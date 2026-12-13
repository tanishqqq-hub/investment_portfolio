from pathlib import Path

from portfolio_api.database import open_connection


MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


def apply_migrations() -> None:
    connection = open_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version VARCHAR(255) NOT NULL PRIMARY KEY,
                applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
            """
        )
        connection.commit()

        for migration_path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            cursor.execute(
                "SELECT version FROM schema_migrations WHERE version=%s",
                (migration_path.name,),
            )
            if cursor.fetchone():
                continue

            statements = [
                statement.strip()
                for statement in migration_path.read_text(encoding="utf-8").split(";")
                if statement.strip()
            ]
            for statement in statements:
                cursor.execute(statement)

            cursor.execute(
                "INSERT INTO schema_migrations (version) VALUES (%s)",
                (migration_path.name,),
            )
            connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        connection.close()


if __name__ == "__main__":
    apply_migrations()
    print("Database migrations applied.")
