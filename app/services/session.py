from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from app.models.tables import *
from sqlmodel import Session
from app.config import JWT_SECRET,JWT_ALGORITHM 
from uuid import UUID
import app.models.refresh_tokens as refdb
import app.models.users as usersdb
from sqlmodel import Session
from fastapi import Request,HTTPException
from app.models.database import SessionDep


def create_access_token(user_id:UUID):
    expire=datetime.now(timezone.utc)+timedelta(minutes=15)
    return jwt.encode(
        {"sub":str(user_id),
         "exp":expire},
        key=JWT_SECRET, #pyright: ignore
        algorithm=JWT_ALGORITHM #pyright: ignore
    )
    
def validate_token(token:str):
    try:
        payload=jwt.decode(token,JWT_SECRET,algorithms=[JWT_ALGORITHM]) #type: ignore
        user_id=UUID(payload.get("sub"))
        return user_id
    except (JWTError , ValueError):
        return None
    

def create_refresh_token(user_id:UUID):
    expire=datetime.now(timezone.utc)+timedelta(days=7)
    return jwt.encode(
        {"sub":str(user_id),
         "exp":expire},
        key=JWT_SECRET, #type: ignore
        algorithm=JWT_ALGORITHM #type: ignore
    )
    
def create_new_session(session:Session,userId:UUID):
    accessTokenStr=create_access_token(user_id=userId)
    refreshTokenStr=create_refresh_token(user_id=userId)
    refTokenObj=RefreshTokens(
        token=refreshTokenStr,
        user_id=userId,
        expires_at=datetime.now(timezone.utc)+timedelta(days=7)
    )
    refdb.addRefreshToken(session=session,token=refTokenObj)
    return(accessTokenStr,refreshTokenStr)

def refresh_access_token(session:Session,refresh_token:str):
    user_id=validate_token(refresh_token)
    if not user_id:
        return
    refTokenObj=refdb.getRefreshTokenOfToken(session=session,
                                             tokenStr=refresh_token)
    if not refTokenObj:
        return
    if refTokenObj.expires_at<=datetime.now(timezone.utc):
        refdb.removeRefreshToken(session=session,
                                 tokenstr=refTokenObj.token)
    newAccessToken=create_access_token(user_id=user_id)
    return newAccessToken 

def removeSessionFromRef(session:Session,refresh_token:str):
    refdb.removeRefreshToken(session=session,tokenstr=refresh_token)
    
    
    
def get_current_user(request:Request,session:SessionDep):
    token=request.cookies.get("access_token")
    if not token:
        user=get_user_from_ref_token(request=request,session=session)
        if not user:
            raise HTTPException(401, "Not Authenticated")
        else: 
            return user
    try:
        user_id= validate_token(token=token)
        if not user_id:
            raise HTTPException(401,"User not found")
        user=usersdb.getUserFromId(session=session,userId=user_id)
        if not user:
            raise HTTPException(401, "User not found")
        return user
    except (JWTError, ValueError):
        raise HTTPException(401,"Invalid Token")
        
        
        
def get_user_from_ref_token(request:Request,session:SessionDep):
    token=request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(401,"Not Authenticated")
    try:
        user_id= validate_token(token=token)
        if not user_id:
            raise HTTPException(401,"User not found")
        user=usersdb.getUserFromId(session=session,userId=user_id)
        if not user:
            raise HTTPException(401, "User not found")
        return user
    except (JWTError, ValueError):
        raise HTTPException(401,"Invalid Token")