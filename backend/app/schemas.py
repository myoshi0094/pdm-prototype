from datetime import datetime
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict


class RoomStatus(str, Enum):
    VACANT       = "vacant"
    OCCUPIED     = "occupied"
    CLEANING     = "cleaning"
    INSPECTED    = "inspected"
    OUT_OF_ORDER = "out_of_order"

class RoomBase(BaseModel):
    room_number:   str
    floor:         int
    room_type:     Literal["single", "double", "suite"]
    status:        RoomStatus = RoomStatus.VACANT
    checkout_time: Optional[datetime] = None
    is_stay:       bool = False
    is_vip:        bool = False
    assigned_to:   Optional[str] = None
    notes:         Optional[str] = None

class RoomCreate(RoomBase):
    pass

class RoomUpdate(BaseModel):
    status:        Optional[RoomStatus] = None
    checkout_time: Optional[datetime] = None
    is_stay:       Optional[bool] = None
    is_vip:        Optional[bool] = None
    assigned_to:   Optional[str] = None
    notes:         Optional[str] = None

class RoomResponse(RoomBase):
    model_config = ConfigDict(from_attributes=True)

    id:             int
    priority_score: float
    updated_at:     datetime
