import firebase_admin
from firebase_admin import credentials, auth
import os

# Initialize Firebase Admin SDK
def init_firebase():
    try:
        if not firebase_admin._apps:
            cred_path = "firebase-credentials.json"
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
                print("Firebase Admin SDK initialized successfully")
            else:
                print("WARNING: firebase-credentials.json not found. Firebase features will fail.")
    except Exception as e:
        print(f"Error initializing Firebase: {str(e)}")

# Create or Get Firebase User
def ensure_firebase_user(email: str, password: str = None, display_name: str = None):
    try:
        # Check if user exists
        user = auth.get_user_by_email(email)
        return user.uid
    except auth.UserNotFoundError:
        # Create user
        print(f"Creating Firebase user for {email}")
        user = auth.create_user(
            email=email,
            password=password if password else "TemporaryPass123!", # Dummy password if not provided
            display_name=display_name
        )
        return user.uid
    except Exception as e:
        print(f"Error ensuring Firebase user: {str(e)}")
        raise e
