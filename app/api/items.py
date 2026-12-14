from fastapi import APIRouter,Query,HTTPException,status

from app.models.database import SessionDep

from typing import Annotated
from app.models import items as itemsdb
from app.schemas import items as ITEMSCHEMA
from app.schemas import item_imgaes as IMAGESCHEMA
from uuid import UUID
from app.models.tables import Items,ItemImages
from app.api.users import UserDep
from app.models.tables import ItemCategory
from app.models import item_images as imagedb

router=APIRouter()

@router.get("/all")
def getAllItems(session:SessionDep,
             limit:Annotated[int, Query(le=10)]=10,
             offset:Annotated[int,Query(ge=0)]=0):
    items=itemsdb.getItems(session=session,limit=limit,offset=offset)
    return items

@router.get("/myActive")
def getMyActiveItems(session:SessionDep,
             user:UserDep,):
    items=itemsdb.getActiveSellerItem(session=session,seller_id=user.id)
    return items


@router.post("/")
def addItem(session:SessionDep,
            item_model:ITEMSCHEMA.CreateItem,
            user:UserDep
            ):
    if item_model.end_time<=item_model.created_at:
        raise HTTPException(406,"End time must be larger than start time")
    
    item=Items(
        **item_model.model_dump(            
        ),
        seller_id=user.id
    )
    insertedItem= itemsdb.addItem(session=session,item=item)
    images=item_model.images
    print(images)
    imagedb.addImages(session=session,images=images,item_id=insertedItem.id)
    
    return {"success":True,"item":item}

@router.get("/")
def getItems(session:SessionDep,
            category:Annotated[ItemCategory|None,Query(examples=["phone"])]=None,
            limit:Annotated[int,Query(le=10)]=10,
            offset:Annotated[int,Query(ge=0)]=0):
    items=itemsdb.getItemsOfCategory(session=session,
                                     category=category,
                                     offset=offset,
                                     limit=limit)
    return items

@router.delete("/")
def removeItem(session:SessionDep,
               item_id:UUID,
               user:UserDep):
    success=itemsdb.removeItemWithCheck(session=session,
                                        item_id=item_id,
                                        user_id=user.id)
    return {"success":success}