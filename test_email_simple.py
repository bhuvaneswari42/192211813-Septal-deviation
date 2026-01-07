import asyncio
import os
from dotenv import load_dotenv
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

# Load env directly
load_dotenv()

# Hardcoded for immediate test to avoid import issues
# Load correctly
MAIL_USERNAME = os.getenv("MAIL_USERNAME", "bhuvaneswarib811@gmail.com")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "pcdb mozu tzzi ftmg").replace(" ", "")

print(f"Testing with User: {MAIL_USERNAME}")
print(f"Testing with Pass: {MAIL_PASSWORD[:4]}**** (Length: {len(MAIL_PASSWORD)})")

conf = ConnectionConfig(
    MAIL_USERNAME=MAIL_USERNAME,
    MAIL_PASSWORD=MAIL_PASSWORD,
    MAIL_FROM=MAIL_USERNAME,
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def simple_send():
    print("Attempting to connect to Gmail...")
    
    message = MessageSchema(
        subject="Test Email from Script",
        recipients=["bhuvaneswari811@gmail.com"], # Send to self
        body="If you see this, the code works!",
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    try:
        await fm.send_message(message)
        print("SUCCESS! Email sent.")
    except Exception as e:
        error_msg = str(e)
        print("\nFATAL ERROR:")
        print(error_msg)
        with open("debug_error.txt", "w") as f:
            f.write(error_msg)

if __name__ == "__main__":
    asyncio.run(simple_send())
