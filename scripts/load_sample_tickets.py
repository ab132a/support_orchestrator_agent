import json
from pathlib import Path

from app.database import get_connection, init_db
from app.schemas.ticket import TicketCreate
from app.services.bootstrap_service import BootstrapService
from app.services.ticket_service import TicketService

BASE_DIR = Path(__file__).resolve().parents[1]
SAMPLE_FILE = BASE_DIR / "seed" / "sample_tickets.json"


def main() -> None:
    init_db()
    conn = get_connection()
    try:
        BootstrapService(conn).seed_if_needed()
        service = TicketService(conn)
        rows = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
        for row in rows:
            service.intake(TicketCreate(**row))
    finally:
        conn.close()
    print(f"Loaded {len(rows)} sample tickets.")


if __name__ == "__main__":
    main()
