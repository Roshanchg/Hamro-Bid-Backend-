from typing import Annotated
from fastapi import APIRouter,Query,Response,Request,HTTPException,status
from uuid import UUID
from app.dependencies import SessionDep
import app.models.users as usersdb
import app.schemas.users as USERSCHEMAS
import app.services.auth as auth
router=APIRouter()

@router.get("/users")
def getUsers(session:SessionDep,limit:Annotated[int,Query(le=10)]=10,
            offset: Annotated[int,Query(le=10)]=0):
    return usersdb.getUsers(session=session,limit=limit,offset=offset)

@router.post("/register")
def register(session:SessionDep,user_model:USERSCHEMAS.CreateUser):
    user=auth.registerUser(session=session,values=user_model)
    user_read=USERSCHEMAS.UserRead.model_validate(user)
    return {"success":True,"user":user_read}

@router.post("/login")
def login(session:SessionDep,response: Response,credentials:USERSCHEMAS.LoginUser):
    user=auth.authenticate(session=session,
                      email=credentials.email,
                      password=credentials.password)
    if user==None:
        raise HTTPException(status_code=500,detail="Internal Error")
    user_read=USERSCHEMAS.UserRead.model_validate(user)
    return {"success":True,"user":user_read}

@router.delete("/delete")
def delete(session:SessionDep,id:UUID):
    user=usersdb.getUserFromId(session=session,userId=id)
    if user==None:
        raise HTTPException (status_code=404,detail="Account Not Found")  
    usersdb.removeUser(session=session,userId=id)
    return {"success":True,"message":"Account Removed"}