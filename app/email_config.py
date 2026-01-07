from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from pydantic import EmailStr
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

# Email configuration for Gmail
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "pcdb mozu tzzi ftmg").replace(" ", "")

print(f"DEBUG: Email Config Loaded. Username: {os.getenv('MAIL_USERNAME', 'bhuvaneswari811@gmail.com')}")
print(f"DEBUG: Password Length: {len(MAIL_PASSWORD)}")

conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME", "bhuvaneswarib811@gmail.com"),
    MAIL_PASSWORD=MAIL_PASSWORD, 
    MAIL_FROM=os.getenv("MAIL_FROM", "bhuvaneswarib811@gmail.com"),
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

fastmail = FastMail(conf)

async def send_password_reset_email(email: EmailStr, reset_token: str):
    """
    Send password reset email with token using Real SMTP (FastAPI-Mail)
    """
    
    # Deep Link for Android App
    reset_link = f"myseptaldeviation://reset?token={reset_token}"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                line-height: 1.6;
                color: #333;
                background-color: #f4f4f4;
                margin: 0;
                padding: 0;
            }}
            .container {{
                max-width: 600px;
                margin: 20px auto;
                background: #ffffff;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 0 10px rgba(0,0,0,0.1);
            }}
            .header {{
                background-color: #0056b3;
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 24px;
            }}
            .content {{
                padding: 30px;
            }}
            .btn {{
                display: inline-block;
                background-color: #007bff;
                color: white;
                padding: 12px 25px;
                text-decoration: none;
                border-radius: 5px;
                font-weight: bold;
                margin: 20px 0;
            }}
            .token-box {{
                background-color: #e9ecef;
                padding: 15px;
                text-align: center;
                border-radius: 4px;
                font-family: monospace;
                font-size: 18px;
                letter-spacing: 2px;
                margin: 20px 0;
            }}
            .footer {{
                background-color: #eee;
                padding: 20px;
                text-align: center;
                font-size: 12px;
                color: #666;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Password Reset Request</h1>
            </div>
            <div class="content">
                <p>Hello,</p>
                <p>We received a request to reset your password for your <strong>Septalyze</strong> account.</p>
                <p>Click the button below to reset your password directly in the app:</p>
                
                <div style="text-align: center;">
                    <a href="{reset_link}" class="btn">Reset Password</a>
                </div>

                <p>Or manually enter the following verification code in the app:</p>
                <div class="token-box">
                    <strong>{reset_token}</strong>
                </div>

                <p><strong>This link and code will expire in 60 minutes.</strong></p>
                <p>If you did not request a password reset, please ignore this email.</p>
            </div>
            <div class="footer">
                <p>&copy; 2025 Septalyze. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    message = MessageSchema(
        subject="Reset Your Septalyze Password",
        recipients=[email],
        body=html_content,
        subtype=MessageType.html
    )
    
    await fastmail.send_message(message)
