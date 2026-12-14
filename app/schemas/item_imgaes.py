from pydantic import BaseModel,Field
from uuid import UUID


class CreateImage(BaseModel):
    url:str
