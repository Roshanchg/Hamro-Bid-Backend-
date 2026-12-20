from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi.exceptions import HTTPException
from pydantic import BaseModel, Field, field_validator

from app.models.tables import ItemCategory, ItemCondition
from app.schemas.item_imgaes import CreateImage
from app.schemas.users import UserPublic


class FormItem(BaseModel):
    title: str = Field(min_length=5)
    description: str | None
    condition: ItemCondition
    category: ItemCategory
    end_time: datetime
    starting_bid: int = Field(ge=1000)
    reserve_bid: int = Field(ge=1000)
    increment_amount: int = Field(ge=100)


class CreateItem(FormItem):
    images: list[str]

    @field_validator("images")
    @classmethod
    def check_image_count(cls, v):
        if not (1 <= len(v) <= 5):
            raise HTTPException(406, "Only 1-5 images are allowed")
        return v


class ItemRead(BaseModel):
    id: UUID
    seller: UserPublic
    images: list[CreateImage]
    title: str = Field(min_length=5)
    description: str | None
    condition: ItemCondition
    category: ItemCategory
    created_at: datetime
    end_time: datetime
    starting_bid: int
    reserve_bid: int
    increment_amount: int

class ItemPublic(BaseModel):
    id: UUID
    seller: UserPublic
    images: list[CreateImage]
    title: str = Field(min_length=5)
    description: str | None
    condition: ItemCondition
    category: ItemCategory
    created_at: datetime
    end_time: datetime
    starting_bid: int
    increment_amount: int
