from app.database import get_connection, init_db
from app.services.bootstrap_service import BootstrapService


def main() -> None:
    init_db()
    conn = get_connection()
    try:
        BootstrapService(conn).seed_if_needed()
    finally:
        conn.close()
    print("Seed completed.")


if __name__ == "__main__":
    main()
