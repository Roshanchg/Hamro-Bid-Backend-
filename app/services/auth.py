from sqlmodel import Session
import app.models.users as usersdb
from fastapi import HTTPException
from app.models.tables import *
import app.schemas.users as USERSCHEMA
import app.utils.cryptography as cr

def authenticate(session:Session,email:str,password:str):
    user=usersdb.getUserFromEmail(session=session,email=email)
    if user==None:
        raise HTTPException(status_code=404, detail="User Not Found")
    auth=cr.matchHash(hash=user.password_hash,password=password)
    if auth:
        return user
    return
    
def registerUser(session:Session,values: USERSCHEMA.CreateUser):
    user=usersdb.getUserFromEmail(session=session,email=values.email)
    if user!=None:
        raise HTTPException(status_code=403, detail="This email is already registered")

    user=Users(
        **values.model_dump(exclude={"password"}),
        password_hash=cr.getHash(values.password)
    )
    usersdb.insertUser(session=session,user=user)
    return user
    print("New User Registered")