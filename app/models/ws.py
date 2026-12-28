from sqlmodel import desc, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import *


async def getWSItems(session: AsyncSession, item_id: str):
    stmt = (
        select(
            Bid.id,  # type: ignore
            Bid.amount,
            Bid.created_at,
            Users.id,
            Users.full_name,
            Items.current_price,
        )
        .join(Bid, Bid.item_id == Items.id)
        .join(Users, Bid.user_id == Users.id)
        .where(Bid.item_id == item_id)
        .order_by(desc(Bid.amount), desc(Bid.created_at))
        .limit(5)
    )
    resp = (await session.exec(stmt)).all()
    return resp
