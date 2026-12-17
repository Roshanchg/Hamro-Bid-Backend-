from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.models.tables import ItemCategory, ItemCondition
from app.schemas.item_imgaes import CreateImage
from app.schemas.users import UserPublic


class CreateItem(BaseModel):
    images: list[CreateImage]
    title: str = Field(min_length=5)
    description: str | None
    condition: ItemCondition
    category: ItemCategory
    created_at: datetime
    end_time: datetime
    starting_bid: int = Field(ge=1)
    reserve_bid: int = Field(ge=1)
    increment_amount: int = Field(ge=1)

    @field_validator("images")
    @classmethod
    def check_image_count(cls, v):
        if not (1 <= len(v) <= 5):
            raise ValueError("items need 1-5 images")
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
