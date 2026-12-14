from app.models import tables
from sqlmodel import Session,select
from uuid import UUID
from app.models.tables import RefreshTokens

def getRefreshTokenOfId(session:Session,id:UUID):
    rt=session.get(ResourceWarning,id)
    return rt

def getRefreshTokenOfToken(session:Session,tokenStr:str):
    rt=session.exec(select(RefreshTokens)
                    .where(RefreshTokens.token==tokenStr)).first()
    return rt

def addRefreshToken(session:Session,token:RefreshTokens):
    oldtoken=getRefreshTokenOfToken(session=session,tokenStr=token.token)
    if(oldtoken):
       session.delete(oldtoken)
       session.commit()
    session.add(token) 
    session.commit()
    
def removeRefreshToken(session:Session,tokenstr:str):
    token=getRefreshTokenOfToken(session=session,tokenStr=tokenstr)
    session.delete(token)
    session.commit()
    


