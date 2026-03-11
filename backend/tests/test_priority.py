import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock
from app.services.priority import calculate_priority

def make_room(**kwargs):
    defaults = dict(
        is_vip=False, status="vacant", checkout_time=None,
        is_stay=False, floor=1
    )
    defaults.update(kwargs)
    room = MagicMock()
    for k, v in defaults.items():
        setattr(room, k, v)
    return room

def test_vip_adds_100():
    room = make_room(is_vip=True)
    assert calculate_priority(room) >= 100

def test_vacant_adds_50():
    room = make_room(status="vacant")
    assert calculate_priority(room) >= 50

@pytest.mark.parametrize("status", ["cleaning", "inspected", "out_of_order"])
def test_non_actionable_status_returns_zero(status):
    room = make_room(status=status)
    assert calculate_priority(room) == 0.0

def test_early_checkout_bonus():
    co_early = datetime(2024, 1, 1, 10, 0, tzinfo=timezone.utc)
    co_late  = datetime(2024, 1, 1, 14, 0, tzinfo=timezone.utc)
    room_early = make_room(checkout_time=co_early)
    room_late  = make_room(checkout_time=co_late)
    assert calculate_priority(room_early) > calculate_priority(room_late)

def test_higher_floor_lower_score():
    room_1f = make_room(floor=1)
    room_5f = make_room(floor=5)
    assert calculate_priority(room_1f) > calculate_priority(room_5f)

def test_vip_outranks_non_vip():
    vip_room    = make_room(is_vip=True, is_stay=True)
    normal_room = make_room(is_vip=False, is_stay=False)
    assert calculate_priority(vip_room) > calculate_priority(normal_room)
