import os
import shutil
import uuid
from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, UploadFile
from fastapi.param_functions import Form
from fastapi.responses import FileResponse

from app.api.users import UserDep
from app.config import ITEMS_DIR
from app.models import items as itemsdb
from app.models.database import SessionDep
from app.models.tables import ItemCategory, Items
from app.schemas import items as ITEMSCHEMA
from app.services.sanitizer import sanitizeFilePath

router = APIRouter()


@router.get("/my")
async def getMyItems(
    session: SessionDep,
    user: UserDep,
):
    rows = await itemsdb.getItemFromSellerId(session=session, seller_id=user.id)
    items = [
        {
            "item": item,
            "images": images,
        }
        for item, images in rows
    ]
    return items


@router.get("/myActive")
async def getMyActiveItems(
    session: SessionDep,
    user: UserDep,
):
    rows = await itemsdb.getActiveSellerItem(session=session, seller_id=user.id)
    items = [
        {
            "item": item,
            "images": images,
        }
        for item, images in rows
    ]
    return items


@router.post("/")
async def addItem(
    session: SessionDep,
    userfiles: list[UploadFile],
    user: UserDep,
    item_model: ITEMSCHEMA.FormItem = Form(),
):
    if item_model.end_time <= datetime.now(timezone.utc):
        raise HTTPException(406, "Invalid End Time")
    serverfiles = []
    for file in userfiles:
        if file.content_type == "image/png":
            ext = ".png"
        elif file.content_type == "image/jpeg":
            ext = ".jpg"
        else:
            raise HTTPException(406, "Only png and jpeg images are allowed")
        filename = str(uuid.uuid4()) + ext
        destination = ITEMS_DIR.joinpath(filename)

        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        serverfiles.append(filename)

    itemd = Items(**item_model.model_dump(), seller_id=user.id)
    _item = await itemsdb.addItem(session=session, item=itemd, images=serverfiles)
    return {"success": True}


@router.get("/")
async def getItems(
    session: SessionDep,
    user: UserDep,
    category: Annotated[ItemCategory | None, Query(examples=["phone"])] = None,
    q: Annotated[str | None, Query()] = None,
    limit: Annotated[int, Query(le=10)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    rows = await itemsdb.getBiddableItemsOfCategory(
        session=session, user=user, category=category, offset=offset, limit=limit, q=q
    )
    items = [
        {
            "item": item.model_dump(exclude={"reserve_bid", "current_bidder"}),
            "seller_name": seller_name,
            "images": images,
        }
        for item, seller_name, images in rows
    ]
    return items


@router.get("/details")
async def getItemOfId(
    session: SessionDep, user: UserDep, item_id: Annotated[UUID, Query()]
):
    item = await itemsdb.getPrettyItemFromId(session=session, id=item_id)
    if item is None:
        raise HTTPException(404, "Item not found")
    resp = {"item": item[0], "seller_name": item[1], "images": item[2]}
    return resp


@router.delete("/")
async def removeItem(session: SessionDep, item_id: UUID, user: UserDep):
    success = await itemsdb.removeItemWithCheck(
        session=session, item_id=item_id, user_id=user.id
    )
    if not success:
        raise HTTPException(401, "Not Authorized")
    return {"success": success}


@router.get("/image/{filename}")
async def getPfp(
    filename: str,
):
    filename = sanitizeFilePath(filename)
    url = ITEMS_DIR.joinpath(filename)
    if not os.path.isfile(url):
        raise HTTPException(404)
    mediaType = "image/png" if filename.split(".")[1] == "png" else "image/jpg"
    return FileResponse(url, media_type=mediaType)


@router.get("/wins")
async def getWonItems(session: SessionDep, user: UserDep):
    items = await itemsdb.getUserWins(session=session, userId=user.id)

    resp = [
        {
            "item": item.model_dump(exclude={"reserve_bid", "current_bidder"}),  # type: ignore
            "seller_name": seller_name,
            "images": images,
        }
        for item, seller_name, images in items
    ]
    return resp


@router.get("/loss")
async def getLossItems(session: SessionDep, user: UserDep):
    items = await itemsdb.getUserLosses(session=session, userId=user.id)

    resp = [
        {
            "item": item.model_dump(exclude={"reserve_bid", "current_bidder"}),  # type: ignore
            "seller_name": seller_name,
            "images": images,
            "my_top_bid": my_top,
        }
        for item, seller_name, images, my_top in items
    ]
    return resp
