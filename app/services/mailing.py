from fastapi.exceptions import HTTPException
from fastapi_mail import (
    ConnectionConfig,
    FastMail,
    MessageSchema,
    MessageType,
)

from app.config import MAIL_FROM, MAIL_PASSWORD, MAIL_USERNAME
from app.schemas.email import EmailSchema
from app.utils.cryptography import generate_otp

conf = ConnectionConfig(
    MAIL_USERNAME=MAIL_USERNAME,  # type: ignore
    MAIL_PASSWORD=MAIL_PASSWORD,  # type: ignore
    MAIL_FROM=MAIL_FROM,  # type: ignore
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
)


async def send_mail(email: EmailSchema, otp: str):
    try:
        message = MessageSchema(
            subject="Password Reset OTP",
            recipients=email.model_dump().get("email"),  # type: ignore
            body=otp,
            subtype=MessageType.plain,
        )
        await FastMail(conf).send_message(message)
        print("Email Sent")

    except Exception as e:
        print(e)
        raise HTTPException(500, "Unable to Send Email")
