from enum import StrEnum


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    WAITING_CUSTOMER = "waiting_customer"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketType(StrEnum):
    BUG = "bug"
    BILLING = "billing"
    ACCESS = "access"
    INTEGRATION = "integration"
    FEATURE_REQUEST = "feature_request"
    PERFORMANCE = "performance"
    DATA = "data"
    GENERAL = "general"


class PriorityLevel(StrEnum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
