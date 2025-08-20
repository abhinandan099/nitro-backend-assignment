import pytest
import io
from fastapi.testclient import TestClient
from app.main import app

def test_root_endpoint(client):
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "File Parser CRUD API"

def test_upload_csv_file(client, sample_csv_file):
    """Test uploading a CSV file"""
    filename, content, content_type = sample_csv_file
    
    response = client.post(
        "/files",
        files={"file": (filename, io.BytesIO(content), content_type)}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "file_id" in data
    assert data["filename"] == filename
    assert data["status"] in ["uploading", "processing"]
    
    return data["file_id"]

def test_get_file_progress(client, sample_csv_file):
    """Test getting file upload progress"""
    # First upload a file
    filename, content, content_type = sample_csv_file
    upload_response = client.post(
        "/files",
        files={"file": (filename, io.BytesIO(content), content_type)}
    )
    file_id = upload_response.json()["file_id"]
    
    # Get progress
    response = client.get(f"/files/{file_id}/progress")
    assert response.status_code == 200
    
    data = response.json()
    assert data["file_id"] == file_id
    assert "status" in data
    assert "progress" in data
    assert 0 <= data["progress"] <= 100

def test_get_file_content_processing(client, sample_csv_file):
    """Test getting file content while processing"""
    # Upload a file
    filename, content, content_type = sample_csv_file
    upload_response = client.post(
        "/files",
        files={"file": (filename, io.BytesIO(content), content_type)}
    )
    file_id = upload_response.json()["file_id"]
    
    # Get content (should be processing)
    response = client.get(f"/files/{file_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["file_id"] == file_id
    assert data["status"] in ["uploading", "processing", "ready"]

def test_list_files(client, sample_csv_file):
    """Test listing all files"""
    # Upload a file first
    filename, content, content_type = sample_csv_file
    client.post(
        "/files",
        files={"file": (filename, io.BytesIO(content), content_type)}
    )
    
    # List files
    response = client.get("/files")
    assert response.status_code == 200
    
    data = response.json()
    assert "files" in data
    assert "total" in data
    assert len(data["files"]) >= 1

def test_delete_file(client, sample_csv_file):
    """Test deleting a file"""
    # Upload a file first
    filename, content, content_type = sample_csv_file
    upload_response = client.post(
        "/files",
        files={"file": (filename, io.BytesIO(content), content_type)}
    )
    file_id = upload_response.json()["file_id"]
    
    # Delete the file
    response = client.delete(f"/files/{file_id}")
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]
    
    # Verify file is deleted
    response = client.get(f"/files/{file_id}")
    assert response.status_code == 404

def test_file_not_found(client):
    """Test accessing non-existent file"""
    response = client.get("/files/non-existent-id")
    assert response.status_code == 404
    
    response = client.get("/files/non-existent-id/progress")
    assert response.status_code == 404
    
    response = client.delete("/files/non-existent-id")
    assert response.status_code == 404

def test_upload_large_file(client):
    """Test uploading a file that exceeds size limit"""
    # Create a large file content (larger than MAX_FILE_SIZE)
    large_content = b"x" * (101 * 1024 * 1024)  # 101MB
    
    response = client.post(
        "/files",
        files={"file": ("large.txt", io.BytesIO(large_content), "text/plain")}
    )
    
    assert response.status_code == 413  # Request Entity Too Large
