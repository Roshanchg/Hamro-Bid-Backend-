from datetime import timedelta

from sqlmodel import desc, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

import app.config as CFG
from app.models.tables import *


async def storeOtp(session: AsyncSession, otp: str, user_id: UUID):
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)
    newOtp = OTP(user_id=user_id, expires_at=expires_at, otp_hash=otp)
    session.add(newOtp)
    await session.commit()


async def getUserOtpCountLastHour(session: AsyncSession, user_id: UUID):
    oneHourGap = datetime.now(timezone.utc) - timedelta(hours=1)
    stmt = (
        select(func.count())
        .select_from(OTP)
        .where(OTP.user_id == user_id, OTP.created_at >= oneHourGap)
    )
    count = (await session.exec(stmt)).one()
    return count


async def getTopOtp(session: AsyncSession, user_id: UUID):
    stmt = (
        select(OTP)
        .where(
            OTP.user_id == user_id,
            OTP.expires_at > datetime.now(timezone.utc),
        )
        .order_by(desc(OTP.created_at))
    )
    row = (await session.exec(stmt)).first()
    if row is None or row.success:
        return None
    return row


async def incrementAttempt(session: AsyncSession, user_id: UUID) -> int:
    otp = await getTopOtp(session=session, user_id=user_id)
    if otp is None:
        return -1
    if otp.attempts >= CFG.MAX_OTP_ATTEMPTS:
        return 1
    else:
        otp.attempts += 1
        await session.commit()
        return 0
