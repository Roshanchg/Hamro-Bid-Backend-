from app.models.tables import *
from sqlmodel import Session, asc,select
from uuid import UUID
from app.schemas import item_imgaes 

def addImages(session:Session,images:list[item_imgaes.CreateImage],item_id:UUID):
    for i,val in enumerate (images):
        imageObj=ItemImages(item_id=item_id,url=val.url,position=i)
        session.add(imageObj)
    session.commit()