import pytest
import os
import tempfile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from main import app

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_upload_csv_file():
    # Create a test CSV file
    csv_content = "name,age,city\nJohn,25,NYC\nJane,30,LA"
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        f.flush()
        
        with open(f.name, 'rb') as file:
            response = client.post(
                "/files",
                files={"file": ("test.csv", file, "text/csv")}
            )
    
    os.unlink(f.name)
    
    assert response.status_code == 200
    data = response.json()
    assert "file_id" in data
    assert data["filename"] == "test.csv"
    assert data["status"] in ["uploading", "processing"]

def test_list_files():
    response = client.get("/files")
    assert response.status_code == 200
    data = response.json()
    assert "files" in data
    assert "total" in data
    assert isinstance(data["files"], list)

def test_file_not_found():
    response = client.get("/files/nonexistent-id")
    assert response.status_code == 404

def test_progress_not_found():
    response = client.get("/files/nonexistent-id/progress")
    assert response.status_code == 404
