import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.config import settings

logger = logging.getLogger(__name__)

def initialize_database():
    """
    Initializes database engine.
    Attempts PostgreSQL if configured in DATABASE_URL; falls back to SQLite if unreachable or not set.
    """
    if settings.DATABASE_URL:
        try:
            logger.info("Attempting connection to PostgreSQL...")
            engine = create_engine(
                settings.DATABASE_URL,
                pool_pre_ping=True
            )
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Successfully connected to PostgreSQL database.")
            return engine, "postgresql"
        except Exception as exc:
            logger.warning(
                "Failed to connect to PostgreSQL (%s). Falling back to SQLite.", exc
            )

    # SQLite Fallback
    logger.info("Configuring SQLite database: %s", settings.SQLITE_URL)
    engine = create_engine(
        settings.SQLITE_URL,
        connect_args={"check_same_thread": False}
    )
    return engine, "sqlite"


engine, DB_DIALECT = initialize_database()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}
from sqlalchemy import MetaData
metadata = MetaData(naming_convention=convention)
Base = declarative_base(metadata=metadata)


def get_db():
    """Dependency that yields a database session per request."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
