from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class RoomSize(str, Enum):
    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"


class BoardingSlotStatus(str, Enum):
    VACANT = "VACANT"
    OCCUPIED = "OCCUPIED"


class BoardingSlotBase(BaseModel):
    slot_number: str = Field(..., min_length=1, max_length=50)
    room_size: RoomSize
    price_per_day: float = Field(..., gt=0)
    status: BoardingSlotStatus = BoardingSlotStatus.VACANT


class BoardingSlotCreate(BoardingSlotBase):
    pass


class BoardingSlotUpdate(BaseModel):
    slot_number: Optional[str] = Field(None, min_length=1, max_length=50)
    room_size: Optional[RoomSize] = None
    price_per_day: Optional[float] = Field(None, gt=0)
    status: Optional[BoardingSlotStatus] = None


class BoardingSlotResponse(BoardingSlotBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class StandardResponse(BaseModel):
    statusCode: int
    message: str
    error: Optional[str] = None
    data: Optional[Any] = None
    path: str
    timestamp: datetime
