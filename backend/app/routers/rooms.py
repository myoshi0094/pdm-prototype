from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Room
from app.schemas import RoomCreate, RoomResponse, RoomUpdate
from app.services.priority import bulk_recalculate, calculate_priority

router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.get("/", response_model=List[RoomResponse])
def list_rooms(
    floor: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Room)
    if floor:
        query = query.filter(Room.floor == floor)
    if status:
        query = query.filter(Room.status == status)

    rooms = query.all()
    rooms = bulk_recalculate(rooms)
    return rooms


@router.get("/top", response_model=List[RoomResponse])
def get_top_priority_rooms(n: int = 3, db: Session = Depends(get_db)):
    rooms = db.query(Room).filter(
        Room.status.in_(["vacant", "occupied"])
    ).all()
    rooms = bulk_recalculate(rooms)
    return rooms[:n]


@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(room_in: RoomCreate, db: Session = Depends(get_db)):
    existing = db.query(Room).filter(Room.room_number == room_in.room_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Room {room_in.room_number} already exists"
        )
    room = Room(**room_in.model_dump())
    room.priority_score = calculate_priority(room)
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


@router.patch("/{room_id}", response_model=RoomResponse)
def update_room_status(
    room_id: int,
    room_in: RoomUpdate,
    db: Session = Depends(get_db)
):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    update_data = room_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(room, field, value)

    room.priority_score = calculate_priority(room)
    db.commit()
    db.refresh(room)
    return room
