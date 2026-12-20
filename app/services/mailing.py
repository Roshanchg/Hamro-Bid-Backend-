from fastapi_mail import (
    ConnectionConfig,
    FastMail,
    MessageSchema,
    MessageType,
)

from app.config import MAIL_FROM, MAIL_PASSWORD, MAIL_USERNAME
from app.schemas.email import EmailSchema

conf = ConnectionConfig(
    MAIL_USERNAME=MAIL_USERNAME,  # type: ignore
    MAIL_PASSWORD=MAIL_PASSWORD,  # type: ignore
    MAIL_FROM=MAIL_FROM,  # type: ignore
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
)


async def send_mail(email: EmailSchema):
    message = MessageSchema(
        subject="Test Email",
        recipients=email.model_dump().get("email"),  # type: ignore
        body="HELLO",
        subtype=MessageType.plain,
    )
    await FastMail(conf).send_message(message)
    print("Email Sent")
