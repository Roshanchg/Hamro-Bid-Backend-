from pydantic import BaseModel, Field
from uuid import UUID   
from fastapi import HTTPException,status
from datetime import datetime,timezone

class CreateUser(BaseModel):
    full_name:str=Field(min_length=5)
    email:str=Field(min_length=5)
    password:str=Field(min_length=8)
    

class  LoginUser(BaseModel):
    email:str=Field(min_length=5)
    password:str=Field(min_length=8)
    
class UserRead(BaseModel):
    id:UUID
    email:str
    full_name:str
    created_at:datetime