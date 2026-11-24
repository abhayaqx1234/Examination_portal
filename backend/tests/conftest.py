import os
import sys
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import Base
from app.dependencies.database import get_db
from app.main import app
from app.models.user import User
from app.models.student import Student
from app.utils.security import hash_password, create_access_token

# In-memory SQLite engine for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def admin_user(db_session):
    user = db_session.query(User).filter(User.username == "admin_tester").first()
    if not user:
        user = User(
            username="admin_tester",
            email="admin_tester@test.com",
            hashed_password=hash_password("AdminPass123!"),
            role="admin",
            is_active=True
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def admin_headers(admin_user):
    token = create_access_token(data={"sub": str(admin_user.id), "username": admin_user.username, "role": "admin"})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def student_user(db_session):
    user = db_session.query(User).filter(User.username == "student_tester").first()
    if not user:
        user = User(
            username="student_tester",
            email="student_tester@test.com",
            hashed_password=hash_password("StudentPass123!"),
            role="student",
            is_active=True
        )
        db_session.add(user)
        db_session.flush()

        student = Student(
            user_id=user.id,
            student_id="ROLL-101",
            full_name="John Doe Student",
            phone="9876543210",
            department="Computer Science"
        )
        db_session.add(student)
        db_session.commit()
        db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def student_headers(student_user):
    token = create_access_token(data={"sub": str(student_user.id), "username": student_user.username, "role": "student"})
    return {"Authorization": f"Bearer {token}"}
