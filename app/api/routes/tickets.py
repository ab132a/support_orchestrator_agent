import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import get_db
from app.schemas.ticket import TicketCommentCreate, TicketCreate, TicketListResponse, TicketRead, TicketStatusUpdate
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketRead, status_code=201)
def create_ticket(payload: TicketCreate, db: sqlite3.Connection = Depends(get_db)):
    return TicketService(db).intake(payload)


@router.get("", response_model=TicketListResponse)
def list_tickets(
    status: str | None = None,
    team: str | None = None,
    limit: int = Query(default=100, le=200),
    offset: int = Query(default=0, ge=0),
    db: sqlite3.Connection = Depends(get_db),
):
    items, total = TicketService(db).list_tickets(status=status, team=team, limit=limit, offset=offset)
    return {"items": items, "total": total}


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: sqlite3.Connection = Depends(get_db)):
    ticket = TicketService(db).get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("/{ticket_id}/comments", response_model=TicketRead)
def add_comment(ticket_id: int, payload: TicketCommentCreate, db: sqlite3.Connection = Depends(get_db)):
    try:
        return TicketService(db).add_comment(ticket_id, payload.author, payload.comment)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{ticket_id}/status", response_model=TicketRead)
def update_status(ticket_id: int, payload: TicketStatusUpdate, db: sqlite3.Connection = Depends(get_db)):
    try:
        return TicketService(db).update_status(ticket_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{ticket_id}/rerun-triage", response_model=TicketRead)
def rerun_triage(ticket_id: int, db: sqlite3.Connection = Depends(get_db)):
    try:
        return TicketService(db).rerun_triage(ticket_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
