import shutil
import uuid
from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
)
from fastapi.responses import FileResponse

import app.models.bids as bidsdb
import app.models.items as itemsdb
import app.models.users as usersdb
import app.models.watchlists as watchdb
import app.schemas.users as USERSCHEMAS
import app.services.session as ses
from app.config import PROFILE_PIC_DIR
from app.models.database import SessionDep
from app.models.tables import Users
from app.services import auth

router = APIRouter()
UserDep = Annotated[Users, Depends(ses.get_current_user)]


@router.post("/register")
async def register(session: SessionDep, user_model: USERSCHEMAS.CreateUser):
    user = await auth.registerUser(session=session, values=user_model)
    user_read = USERSCHEMAS.UserRead.model_validate(user)
    return {"success": True, "user": user_read}


@router.post("/login")
async def login(
    session: SessionDep, response: Response, credentials: USERSCHEMAS.LoginUser
):
    user = await auth.authenticate(
        session=session, email=credentials.email, password=credentials.password
    )
    if user == None:
        raise HTTPException(status_code=404, detail="User Does Not Exist")
    tokenTuple = await ses.create_new_session(session=session, userId=user.id)
    if not tokenTuple:
        raise HTTPException(500, "Could not create user")
    accessToken, refreshToken = tokenTuple
    response.set_cookie(
        "access_token", accessToken, httponly=True, secure=True, max_age=900
    )
    response.set_cookie(
        "refresh_token", refreshToken, httponly=True, secure=True, max_age=604800
    )
    user_read = USERSCHEMAS.UserRead.model_validate(user)
    return {"success": True, "user": user_read}


@router.delete("/deleteMe")
async def deleteMe(session: SessionDep, user: UserDep, response: Response):
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    await usersdb.removeUser(session=session, userId=user.id)
    return {"success": True}


@router.get("/whoami")
async def me(session: SessionDep, user: UserDep):
    read_user = USERSCHEMAS.UserRead.model_validate(user)
    return read_user


@router.delete("/logout")
async def logout(session: SessionDep, request: Request, response: Response):
    refreshToken = request.cookies.get("refresh_token")
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    if refreshToken:
        await ses.removeSessionFromRef(session=session, refresh_token=refreshToken)
    return {"success": True}


@router.post("/refresh")
async def refreshAuth(
    session: SessionDep,
    response: Response,
    request: Request,
):
    ref_token = request.cookies.get("refresh_token")
    if not ref_token:
        raise HTTPException(400, "No Refresh Token In Cookie")
    newAccessToken = await ses.refresh_access_token(
        session=session, refresh_token=ref_token
    )
    if not newAccessToken:
        raise HTTPException(500, "Unable to Refresh the token")
    response.set_cookie(
        "access_token", newAccessToken, httponly=True, secure=True, max_age=900
    )
    return {"success": True}


@router.patch("/pfp")
async def uploadFile(
    session: SessionDep,
    file: Annotated[UploadFile, File()],
    user: Annotated[Users, Depends(ses.get_current_user)],
):

    if file.content_type == "image/png":
        ext = ".png"
    elif file.content_type == "image/jpeg":
        ext = ".jpg"
    else:
        raise HTTPException(406, "Only png and jpeg images are allowed")
    filename = str(uuid.uuid4()) + ext
    destination = PROFILE_PIC_DIR.joinpath(Path(filename))
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    await usersdb.setPfp(session=session, path=filename, user=user)
    return {"success": True}


@router.patch("resetPassword")
async def resetPassword():
    pass


@router.get("/stats")
async def getUserCardInfo(session: SessionDep, user: UserDep):
    bids = await bidsdb.getUserBidItemCount(session=session, userId=user.id)
    watchlists = await watchdb.getUsersWatchlistCount(session=session, userId=user.id)
    listings = await itemsdb.getUsersListingCount(session=session, userId=user.id)
    wins = await itemsdb.getUsersWinCount(session=session, userId=user.id)

    return {"active_bids": bids, "watchlists": watchlists, "active_listings": listings, "wins": wins}


@router.get("/pfp/{user_id}")
async def getPfp(
    session: SessionDep,
    user_id: UUID,
):
    tuser = await usersdb.getUserFromId(session=session, userId=user_id)
    if not tuser:
        raise HTTPException(404, "Not Found")
    else:
        path = PROFILE_PIC_DIR.joinpath(tuser.profile_img_path)
    if not path.is_file():
        raise HTTPException(404, "Not Found")
    mediaType = (
        "image/png" if tuser.profile_img_path.split(".")[1] == "png" else "image/jpg"
    )
    return FileResponse(path, media_type=mediaType)
