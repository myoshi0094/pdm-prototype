from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from app.models import Room

W_VIP            = 100
W_VACANT         = 50
W_EARLY_CHECKOUT = 30
W_OUT_ROOM       = 20
W_FLOOR_PENALTY  = -2


def calculate_priority(room: Room, now: Optional[datetime] = None) -> float:
    if now is None:
        now = datetime.now(timezone.utc)

    if room.status in ("cleaning", "inspected", "out_of_order"):
        return 0.0

    score: float = 0.0

    if room.is_vip:
        score += W_VIP

    if room.status == "vacant":
        score += W_VACANT

    if room.checkout_time is not None:
        co = room.checkout_time
        if co.tzinfo is None:
            co = co.replace(tzinfo=timezone.utc)
        cutoff = co.replace(hour=11, minute=0, second=0, microsecond=0)
        if co <= cutoff:
            score += W_EARLY_CHECKOUT
        if co < now:
            score += 10

    if not room.is_stay:
        score += W_OUT_ROOM

    score += W_FLOOR_PENALTY * (room.floor - 1)

    return max(score, 0.0)


def bulk_recalculate(rooms: List[Room]) -> List[Room]:
    for room in rooms:
        room.priority_score = calculate_priority(room)
    return sorted(rooms, key=lambda r: r.priority_score, reverse=True)
