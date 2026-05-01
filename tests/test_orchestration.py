import sqlite3

from app.database import init_db
from app.schemas.ticket import TicketCreate
from app.services.bootstrap_service import BootstrapService
from app.services.ticket_service import TicketService


def build_session() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE teams (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, description TEXT NOT NULL, skills TEXT NOT NULL, business_hours TEXT NOT NULL);
        CREATE TABLE kb_articles (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, category TEXT NOT NULL, keywords TEXT NOT NULL, solution TEXT NOT NULL, linked_team TEXT NOT NULL, source TEXT NOT NULL);
        CREATE TABLE tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, external_ref TEXT, title TEXT NOT NULL, description TEXT NOT NULL, customer_name TEXT NOT NULL, customer_email TEXT NOT NULL, company TEXT, channel TEXT NOT NULL, environment TEXT NOT NULL, product_area TEXT, raw_payload TEXT NOT NULL, ticket_type TEXT NOT NULL, priority TEXT NOT NULL, assigned_team TEXT NOT NULL, matched_kb_title TEXT, kb_confidence REAL NOT NULL, duplicate_of_ticket_id INTEGER, extracted_entities TEXT NOT NULL, triage_summary TEXT NOT NULL, draft_reply TEXT NOT NULL, suggested_actions TEXT NOT NULL, sla_deadline TEXT, sentiment_score REAL NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE ticket_comments (id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id INTEGER NOT NULL, author TEXT NOT NULL, comment TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE audit_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id INTEGER, actor TEXT NOT NULL, event_type TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL);
        """
    )
    conn.commit()
    return conn


def test_ticket_intake_routes_integration_issue() -> None:
    db = build_session()
    BootstrapService(db).seed_if_needed()
    service = TicketService(db)
    ticket = service.intake(
        TicketCreate(
            title="Production webhook API returns 401",
            description="All production callbacks fail with 401 after release and impact all tenants.",
            customer_name="Alice",
            customer_email="alice@example.com",
            company="Acme",
            channel="slack",
            environment="production",
            product_area="webhooks",
        )
    )
    assert ticket.ticket_type == "integration"
    assert ticket.priority in {"P1", "P2"}
    assert ticket.assigned_team == "Platform Integrations"
    assert ticket.matched_kb_title is not None
    assert ticket.kb_confidence > 0


def test_ticket_intake_routes_billing_issue() -> None:
    db = build_session()
    BootstrapService(db).seed_if_needed()
    service = TicketService(db)
    ticket = service.intake(
        TicketCreate(
            title="客户重复扣费",
            description="订单 order-999999 出现两次扣费，需要退款和发票处理。",
            customer_name="张三",
            customer_email="zhang@example.com",
            company="Foo",
            channel="portal",
            environment="production",
            product_area="billing",
        )
    )
    assert ticket.ticket_type == "billing"
    assert ticket.assigned_team == "Finance Support"
    assert "999999" in " ".join(ticket.extracted_entities.get("order_refs", []))
