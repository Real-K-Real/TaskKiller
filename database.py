import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "tasks.db"
MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


def get_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    connection = sqlite3.connect(DATABASE_PATH)

    print("Путь к используемой БД:", DATABASE_PATH)
    """
    тест
    """

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()

        migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))

        for migration_file in migration_files:
            version = migration_file.stem

            result = connection.execute(
                "SELECT version FROM schema_migrations WHERE version = ?",
                (version,)
            ).fetchone()

            if result is not None:
                continue

            sql = migration_file.read_text(encoding="utf-8")

            safe_version = version.replace("'", "''")

            try:
                connection.executescript(
                    "BEGIN;\n"
                    + sql
                    + "\nINSERT INTO schema_migrations (version) "
                    + f"VALUES ('{safe_version}');\n"
                    + "COMMIT;"
                )
                print(f"Миграция {version} успешно выполнена")

            except Exception:
                connection.rollback()
                raise

    finally:
        connection.close()

