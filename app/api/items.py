from fastapi import APIRouter,Query

from app.models.database import SessionDep

from typing import Annotated
from app.models import items as itemsdb
from app.schemas import items as ITEMSCHEMA
from app.schemas import item_imgaes as IMAGESCHEMA
from uuid import UUID
from app.models.tables import Items,ItemImages

router=APIRouter()

@router.get("/all")
def getItems(session:SessionDep,
             limit:Annotated[int, Query(le=10)]=10,
             offset:Annotated[int,Query(ge=0)]=0):
    items=itemsdb.getItems(session=session,limit=limit,offset=offset)
    return items

@router.post("/")
def addItem(session:SessionDep,
            item_model:ITEMSCHEMA.CreateItem
            ):
    item=Items(
        **item_model.model_dump(
            
        )
    )
    itemsdb.addItem(session=session,item=item)
    return {"success":True,"item":item}
@router.post("/image")
def addImage(session:SessionDep,image:IMAGESCHEMA.CreateImage):
    pass

@router.get("/")
def getItem(session:SessionDep,
            category:Annotated[str|None,Query(examples=["phone"])]=None,
            limit:Annotated[int,Query(le=10)]=10,
            offset:Annotated[int,Query(ge=0)]=0):
    items=itemsdb.getItemsOfCategory(session=session,
                                     category=category,
                                     offset=offset,
                                     limit=limit)
    return items

@router.delete("/")
def removeItem(session:SessionDep,
               item_id:UUID):
    itemsdb.removeItem(session=session,item_id=item_id)
    return {"success":True}