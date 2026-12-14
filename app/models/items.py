from app.models.tables import *
from sqlmodel import Session, asc,select
from uuid import UUID

def getItems(session:Session,limit:int=10,offset:int=0):
    items=session.exec(select(Items)
                       .limit(limit)
                       .offset(offset)
                       .order_by(asc(Items.end_time))).all()
    return items

def getBiddableItems(session:Session,limit:int=10,offset:int=0):
    items=session.exec(select(Items)
                           .where(Items.end_time >datetime.now(timezone.utc))
                           .limit(limit)
                           .offset(offset)
                           .order_by(asc(Items.end_time))).all()
    return items

def getItemFromId(session:Session,id:UUID):
    item=session.get(Items,id)
    return item

def getItemFromSellerId(session:Session,seller_id:UUID):
    items=session.exec(select(Items)
                       .where(Items.seller_id==seller_id)
                       .order_by(asc(Items.end_time))).all()
    return items

def getActiveSellerItem(session:Session,seller_id:UUID):
    items=session.exec(select(Items)
                           .where(Items.seller_id==seller_id)
                           .where(Items.end_time >datetime.now(timezone.utc))
                           .order_by(asc(Items.end_time))).all()
    return items

def getItemsOfCategory(session:Session,category:str |None,
                       offset:int,limit:int=10):
    if(category!=None):
        items=session.exec(select(Items)
                        .where(Items.category==category)
                       .where(Items.end_time >datetime.now(timezone.utc))
                        .order_by(asc(Items.end_time))
                        .limit(limit)
                        .offset(offset)).all()
    else:
        items=session.exec(select(Items)
                                .where(Items.end_time >datetime.now(timezone.utc))
                                .order_by(asc(Items.end_time))
                                .limit(limit)
                                .offset(offset)).all()
    return items


def addItem(session:Session,item:Items):
    session.add(item)
    session.commit()
    session.refresh(item)
    return item
    
def removeItem(session:Session, item_id:UUID):
    item=getItemFromId(session=session,id=item_id)
    if(item==None):
        return 
    session.delete(item)
    session.commit()
def removeItemWithCheck(session:Session,item_id:UUID,user_id:UUID):
    item=getItemFromId(session=session,id=item_id)
    if(item==None or item.seller_id!=user_id):
        return False
    session.delete(item)
    session.commit()
    return True
