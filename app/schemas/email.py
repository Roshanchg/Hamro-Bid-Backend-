from typing import List

from fastapi_mail import NameEmail
from pydantic import BaseModel


class EmailSchema(BaseModel):
    email: List[NameEmail]
