import os
import logging
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password

logger = logging.getLogger(__name__)


def seed_admin_user(db: Session = None) -> User:
    """
    Initializes default administrator user if no admin exists.
    Configurable via environment variables.
    """
    should_close = False
    if db is None:
        db = SessionLocal()
        should_close = True

    try:
        admin_username = os.getenv("ADMIN_USERNAME", "admin")
        admin_email = os.getenv("ADMIN_EMAIL", "admin@examportal.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "Admin@12345")

        existing_admin = db.query(User).filter(User.role == "admin").first()
        if existing_admin:
            logger.info("Admin user already exists: %s", existing_admin.username)
            return existing_admin

        new_admin = User(
            username=admin_username,
            email=admin_email,
            hashed_password=hash_password(admin_password),
            role="admin",
            is_active=True
        )
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        logger.info("Created default administrator: %s (%s)", admin_username, admin_email)
        print(f"Default Admin created successfully:\n  Username: {admin_username}\n  Password: {admin_password}")
        return new_admin
    finally:
        if should_close:
            db.close()


if __name__ == "__main__":
    seed_admin_user()
