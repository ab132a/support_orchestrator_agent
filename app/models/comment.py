from dataclasses import dataclass


@dataclass
class TicketComment:
    id: int
    ticket_id: int
    author: str
    comment: str
    created_at: str
