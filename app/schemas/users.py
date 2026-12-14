from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID   
from fastapi import HTTPException,status
from datetime import datetime,timezone


class CreateUser(BaseModel):
    full_name:str=Field(min_length=3)
    email:str=Field(min_length=5)
    password:str=Field(min_length=8)
    

class  LoginUser(BaseModel):
    email:str=Field(min_length=5)
    password:str=Field(min_length=8)
    
class UserRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:UUID
    email:str
    full_name:str
    created_at:datetime
    profile_img_path:str
    
class UserPublic(BaseModel):
    id:UUID
    full_name:str
    profile_img_path:str