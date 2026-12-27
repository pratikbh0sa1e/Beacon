"""Initialize developer account on first run"""
import secrets
import string
import os
from sqlalchemy.orm import Session
import bcrypt
from backend.database import SessionLocal, User
from backend.constants.roles import DEVELOPER, STUDENT


# def generate_secure_password(length: int = 32) -> str:
#     """Generate a cryptographically secure random password"""
#     alphabet = string.ascii_letters + string.digits + string.punctuation
#     password = ''.join(secrets.choice(alphabet) for _ in range(length))
#     return password
def generate_secure_password(length: int = 32) -> str:
    """Generate a cryptographically secure random password (JSON-safe)"""
    # Exclude characters that break JSON or shell scripts: " ' \ `
    unsafe_chars = "\"'\\`"
    
    # Create safe punctuation list
    safe_punctuation = "".join([c for c in string.punctuation if c not in unsafe_chars])
    
    alphabet = string.ascii_letters + string.digits + safe_punctuation
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def initialize_demo_account():
    """Create demo account only when ENABLE_DEMO_ACCOUNT=true."""
    if os.getenv("ENABLE_DEMO_ACCOUNT", "false").lower() != "true":
        return

    demo_password = os.getenv("DEMO_ACCOUNT_PASSWORD")
    if not demo_password:
        print("⚠ ENABLE_DEMO_ACCOUNT=true but DEMO_ACCOUNT_PASSWORD is not set; skipping demo account creation")
        return

    db: Session = SessionLocal()
    
    try:
        demo_user = db.query(User).filter(User.email == "demo@beacon.system").first()
        
        if demo_user:
            print("✓ Demo account already exists (demo@beacon.system)")
            return
        
        password_hash = hash_password(demo_password)
        
        demo_user = User(
            name="Demo User",
            email="demo@beacon.system",
            password_hash=password_hash,
            role=STUDENT,
            institution_id=None,
            approved=True,
            email_verified=True
        )
        
        db.add(demo_user)
        db.commit()
        print("✓ Demo account created (demo@beacon.system)")
        
    except Exception as e:
        print(f"❌ Error creating demo account: {str(e)}")
        db.rollback()
    finally:
        db.close()


def initialize_developer_account():
    """
    Create initial developer account if none exists
    
    This runs once on application startup
    The password is printed to console and should be stored securely
    
    To reset password: Set environment variable RESET_DEVELOPER_PASSWORD=true
    """
    db: Session = SessionLocal()
    
    try:
        # Check if developer account exists
        developer = db.query(User).filter(User.role == DEVELOPER).first()
        
        # Check if password reset is requested via environment variable
        reset_password = os.getenv("RESET_DEVELOPER_PASSWORD", "false").lower() == "true"
        
        if developer and not reset_password:
            print("✓ Developer account already exists")
            print("  Email: root@beacon.system")
            print("  To reset password, set RESET_DEVELOPER_PASSWORD=true in .env")
            return
        
        # Prefer env-supplied password so plaintext secrets are never printed to logs
        is_prod = bool(os.getenv("RENDER")) or os.getenv("ENVIRONMENT", "").lower() == "production"
        password = os.getenv("DEVELOPER_PASSWORD") or generate_secure_password(32)
        password_hash = hash_password(password)
        
        if developer and reset_password:
            # Update existing developer password
            developer.password_hash = password_hash
            db.commit()
            
            print("🔄 Developer password reset (root@beacon.system)")
            if not is_prod and not os.getenv("DEVELOPER_PASSWORD"):
                print(f"   New Password: {password}")
            
        else:
            # Create new developer account
            developer = User(
                name="System Administrator",
                email="root@beacon.system",
                password_hash=password_hash,
                role=DEVELOPER,
                institution_id=None,
                approved=True,
                email_verified=True
            )
            
            db.add(developer)
            db.commit()
            
            print("🔐 Developer account created (root@beacon.system)")
            if not is_prod and not os.getenv("DEVELOPER_PASSWORD"):
                print(f"   Password: {password}")
            
    except Exception as e:
        print(f"❌ Error with developer account: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    # Can be run standalone for testing
    print("Initializing accounts...")
    initialize_developer_account()
    initialize_demo_account()
    print("Account initialization complete!")