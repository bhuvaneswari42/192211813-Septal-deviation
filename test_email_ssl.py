import asyncio
import os
from dotenv import load_dotenv
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

# Load env directly
load_dotenv()

# Hardcoded for immediate test to avoid import issues
MAIL_USERNAME = os.getenv("MAIL_USERNAME", "bhuvaneswarib811@gmail.com")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "pcdb mozu tzzi ftmg").replace(" ", "")

print(f"Testing with User: {MAIL_USERNAME}")
print(f"Testing with Pass: {MAIL_PASSWORD[:4]}**** (Length: {len(MAIL_PASSWORD)})")

conf = ConnectionConfig(
    MAIL_USERNAME=MAIL_USERNAME,
    MAIL_PASSWORD=MAIL_PASSWORD,
    MAIL_FROM=MAIL_USERNAME,
    MAIL_PORT=465,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=True,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def simple_send():
    print("Attempting to connect to Gmail via SSL (Port 465)...")
    
    message = MessageSchema(
        subject="Test Email SSL",
        recipients=["bhuvaneswari811@gmail.com"], 
        body="If you see this, SSL 465 works!",
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    try:
        await fm.send_message(message)
        print("SUCCESS! Email sent via SSL.")
    except Exception as e:
        error_msg = str(e)
        print("\nFATAL ERROR:")
        print(error_msg)

if __name__ == "__main__":
    asyncio.run(simple_send())
