import os
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.db.models import User

# from tests.test_main import app  # Use test-specific app
from app.main import app

# Create a single shared engine for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def client():
    """Create a test client with a fresh database for each test."""
    # Create all tables for this test
    Base.metadata.create_all(bind=engine)

    # Create a connection and transaction for this test
    connection = engine.connect()
    transaction = connection.begin()
    db_session = TestingSessionLocal(bind=connection)

    # Add sample users to this session
    user_1 = User(name="Test_1", email="Test_1@example.com", api_key="test")
    user_2 = User(name="Test_2", email="Test_2@example.com", api_key="test2")
    db_session.add(user_1)
    db_session.add(user_2)
    db_session.commit()

    # Override the dependency to use this specific session
    def override_get_db():
        try:
            yield db_session
        finally:
            pass  # Don't close session here, we'll handle it in the fixture

    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)
    yield test_client

    # Clean up
    app.dependency_overrides.clear()
    db_session.close()
    transaction.rollback()
    connection.close()
    Base.metadata.drop_all(bind=engine)
