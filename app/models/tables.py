from sqlmodel import SQLModel, Field,Index
import uuid
from uuid import UUID 
from datetime import datetime, timezone

class Users(SQLModel, table=True):
    __tablename__="users" #pyright: ignore
    id: UUID = Field(default_factory=uuid.uuid4,primary_key=True)
    email: str=Field(nullable=False,index=True,unique=True)
    password_hash:str = Field(nullable=False)
    full_name: str = Field(nullable= False, min_length=3)
    profile_img_path: str=Field(default="default.png")
    created_at: datetime =Field(default_factory=lambda:datetime.now(timezone.utc),index=True)
    auth_provider: str =Field(max_length=100,default="local")
    provider_id: str| None=Field(max_length=255,nullable=True)