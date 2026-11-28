"""Pytest configuration and fixtures."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.config import settings

# Use in-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with overridden database."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_incident_data():
    """Sample incident data for testing."""
    return {
        "farmer_name": "Test Farmer",
        "contact": "+91-9876543210",
        "village": "Test Village",
        "district": "Test District",
        "state": "Uttarakhand",
        "latitude": 30.0668,
        "longitude": 79.0193,
        "crop": "wheat",
        "incident_type": "hailstorm",
        "damage_description": "Heavy hailstorm damaged 50% of crop",
        "workflow_status": "draft"
    }


@pytest.fixture
def demo_mode():
    """Ensure demo mode is active for tests."""
    original_mode = settings.ai_mode
    settings.ai_mode = "demo"
    yield
    settings.ai_mode = original_mode
