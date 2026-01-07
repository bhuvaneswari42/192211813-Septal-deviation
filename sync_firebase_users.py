from app.database import get_session
from app.models import User
from sqlmodel import select, Session
from app.firebase_utils import init_firebase, ensure_firebase_user
from app.database import create_db_and_tables

def sync_users():
    print("Starting User Sync to Firebase...")
    
    # Init DB and Firebase
    create_db_and_tables()
    init_firebase()
    
    # Get all SQL users
    session = next(get_session())
    try:
        users = session.exec(select(User)).all()
        print(f"Found {len(users)} users in SQL database")
        
        count = 0
        for user in users:
            try:
                # Create/Get in Firebase
                # Note: We don't have their raw password, so we set a dummy one.
                # The user will reset it anyway via email link!
                uid = ensure_firebase_user(
                    email=user.email,
                    password="PleaseResetPassword1!",
                    display_name=user.full_name
                )
                print(f"Synced: {user.email} -> {uid}")
                count += 1
            except Exception as e:
                print(f"Failed to sync {user.email}: {str(e)}")
        
        print(f"Sync Complete! Synced {count}/{len(users)} users.")
        
    except Exception as e:
        print(f"Scanning failed: {str(e)}")
    finally:
        session.close()

if __name__ == "__main__":
    sync_users()
