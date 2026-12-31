import uuid
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID

from sqlmodel import CheckConstraint, Field, Index, SQLModel, UniqueConstraint


class Users(SQLModel, table=True):
    __tablename__ = "users"  # pyright: ignore
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(nullable=False, index=True, unique=True)
    password_hash: str | None = Field(nullable=True)
    full_name: str = Field(nullable=False, min_length=3)
    profile_img_path: str = Field(default="default.png")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), index=True
    )
    auth_provider: str = Field(max_length=100, default="local")
    provider_id: str | None = Field(max_length=255, nullable=True)


class ItemCategory(str, Enum):
    PHONE = "phone"
    LAPTOPS = "laptop"
    BIKES = "bike"
    OTHERS = "other"


class ItemCondition(str, Enum):
    MINT = "mint"
    GOOD = "good"
    FAIR = "fair"


class Items(SQLModel, table=True):
    __tablename__ = "items"  # pyright: ignore

    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    seller_id: UUID | None = Field(
        foreign_key="users.id", ondelete="SET NULL", nullable=True
    )
    title: str = Field(nullable=False, min_length=5)
    description: str | None = Field(
        nullable=True,
    )
    condition: ItemCondition = Field(nullable=False)
    category: ItemCategory = Field(nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    end_time: datetime = Field(nullable=False)
    starting_bid: int = Field(nullable=False)
    reserve_bid: int = Field(nullable=False)
    increment_amount: int = Field(nullable=False)
    current_price: int | None = Field(nullable=True)
    current_bidder: UUID | None = Field(
        foreign_key="users.id", ondelete="SET NULL", nullable=True
    )
    __table_args = (
        Index("ix_seller_endtime", "seller_id", "end_time"),
        Index("ix_category_endtime", "category", "end_time"),
        CheckConstraint("starting_bid > 0", name="ck_item_starting_bid_positive"),
        CheckConstraint(
            "reserve_bid >= starting_bid", name="ck_item_reserve_gte_starting"
        ),
    )


class Bid(SQLModel, table=True):
    __tablename__ = "bids"  # pyright: ignore
    id: UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    item_id: UUID = Field(foreign_key="items.id", ondelete="CASCADE")
    user_id: UUID = Field(foreign_key="users.id", ondelete="CASCADE")
    amount: int = Field(nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    __table_args = (
        CheckConstraint("amount > 0", name="ck_bid_amount_positive"),
        Index("ix_bids_item_amount", "item_id", "amount"),
        Index("ix_bids_user_created", "user_id", "created_at"),
        UniqueConstraint("item_id", "amount"),
    )


class ItemImages(SQLModel, table=True):
    __tablename__ = "item_images"  # pyright: ignore
    id: UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    item_id: UUID = Field(foreign_key="items.id", index=True, ondelete="CASCADE")
    url: str = Field(
        nullable=False,
    )
    position: int = Field(
        nullable=False,
    )
    __table_args__ = (
        UniqueConstraint("item_id", "position"),
        CheckConstraint("position >= 0 AND position <=4", name="ck_position_window"),
    )


class WatchLists(SQLModel, table=True):
    __tablename__ = "watchlists"  # pyright: ignore
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", ondelete="CASCADE")
    item_id: UUID = Field(foreign_key="items.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    __table_args__ = (
        UniqueConstraint("user_id", "item_id"),
        Index("idx_user_created_at", "user_id", "created_at"),
    )


class RefreshTokens(SQLModel, table=True):
    __tablename__ = "refresh_tokens"  # type: ignore
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    token: str = Field(unique=True, index=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, ondelete="CASCADE")
    expires_at: datetime


class OTP(SQLModel, table=True):
    __tablename__ = "otps"  # type: ignore
    id: UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", ondelete="CASCADE")
    otp_hash: str = Field(index=True)
    attempts: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: datetime
    success: bool = Field(default=False)
    __table_args__ = (
        Index("idx_otpuser_created_at", "user_id", "created_at"),
        Index("idx_expires_at", "expires_at"),
    )
