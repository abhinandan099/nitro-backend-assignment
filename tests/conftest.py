import pytest
import os
import tempfile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.config import settings

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def client():
    # Create test database tables
    Base.metadata.create_all(bind=engine)
    
    # Create test upload directory
    test_upload_dir = tempfile.mkdtemp()
    settings.upload_dir = test_upload_dir
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Cleanup
    Base.metadata.drop_all(bind=engine)
    os.unlink("test.db")

@pytest.fixture
def sample_csv_file():
    content = "name,age,city\nJohn,25,New York\nJane,30,Los Angeles\nBob,35,Chicago"
    return ("test.csv", content.encode(), "text/csv")

@pytest.fixture
def sample_pdf_content():
    # Simple PDF content for testing
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n"
