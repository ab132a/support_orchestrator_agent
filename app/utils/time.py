from __future__ import annotations

from datetime import UTC, datetime, timedelta


def compute_sla_deadline(priority: str) -> datetime:
    mapping = {
        "P1": timedelta(hours=1),
        "P2": timedelta(hours=4),
        "P3": timedelta(hours=12),
        "P4": timedelta(days=2),
    }
    return datetime.now(UTC) + mapping.get(priority, timedelta(hours=12))
