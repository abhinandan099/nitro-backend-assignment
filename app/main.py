from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
import aiofiles
from pathlib import Path

from app.database import get_db, engine
from app.models import Base, FileRecord
from app.schemas import (
    FileUploadResponse, FileProgressResponse, FileContentResponse,
    FileListResponse, FileListItem, ErrorResponse
)
from app.tasks import parse_file
from app.config import settings

# Create tables
Base.metadata.create_all(bind=engine)

# Create upload directory
Path(settings.upload_dir).mkdir(exist_ok=True)

app = FastAPI(
    title="File Parser CRUD API",
    description="A backend application for uploading, parsing, and managing files with progress tracking",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {"message": "File Parser CRUD API", "version": "1.0.0"}

@app.post("/files", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a file and start processing"""
    
    # Validate file size
    if file.size and file.size > settings.max_file_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed size of {settings.max_file_size} bytes"
        )
    
    # Create file record
    file_record = FileRecord(
        filename=file.filename,
        original_filename=file.filename,
        file_size=file.size or 0,
        mime_type=file.content_type or "application/octet-stream",
        status="uploading",
        progress=0.0
    )
    
    db.add(file_record)
    db.commit()
    db.refresh(file_record)
    
    try:
        # Save file to disk
        file_path = os.path.join(settings.upload_dir, f"{file_record.id}_{file.filename}")
        file_record.file_path = file_path
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Update file size if not provided
        if not file_record.file_size:
            file_record.file_size = len(content)
        
        # Update status and start background parsing
        file_record.status = "processing"
        file_record.progress = 5.0
        db.commit()
        
        # Start background task
        parse_file.delay(file_record.id, file_path, file_record.mime_type)
        
        return FileUploadResponse(
            file_id=file_record.id,
            filename=file_record.filename,
            status=file_record.status,
            message="File uploaded successfully. Processing started."
        )
        
    except Exception as e:
        # Mark as failed
        file_record.status = "failed"
        file_record.error_message = str(e)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file: {str(e)}"
        )

@app.get("/files/{file_id}/progress", response_model=FileProgressResponse)
async def get_file_progress(file_id: str, db: Session = Depends(get_db)):
    """Get upload/processing progress for a file"""
    
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    return FileProgressResponse(
        file_id=file_record.id,
        status=file_record.status,
        progress=file_record.progress
    )

@app.get("/files/{file_id}", response_model=FileContentResponse)
async def get_file_content(file_id: str, db: Session = Depends(get_db)):
    """Get parsed file content"""
    
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if file_record.status in ["uploading", "processing"]:
        return FileContentResponse(
            file_id=file_record.id,
            filename=file_record.filename,
            status=file_record.status,
            message="File upload or processing in progress. Please try again later."
        )
    
    elif file_record.status == "failed":
        return FileContentResponse(
            file_id=file_record.id,
            filename=file_record.filename,
            status=file_record.status,
            message=f"File processing failed: {file_record.error_message}"
        )
    
    else:  # status == "ready"
        return FileContentResponse(
            file_id=file_record.id,
            filename=file_record.filename,
            status=file_record.status,
            content=file_record.parsed_content
        )

@app.get("/files", response_model=FileListResponse)
async def list_files(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all uploaded files with metadata"""
    
    files = db.query(FileRecord).offset(skip).limit(limit).all()
    total = db.query(FileRecord).count()
    
    file_items = [
        FileListItem(
            id=f.id,
            filename=f.filename,
            original_filename=f.original_filename,
            file_size=f.file_size,
            mime_type=f.mime_type,
            status=f.status,
            progress=f.progress,
            created_at=f.created_at
        )
        for f in files
    ]
    
    return FileListResponse(files=file_items, total=total)

@app.delete("/files/{file_id}")
async def delete_file(file_id: str, db: Session = Depends(get_db)):
    """Delete a file and its parsed content"""
    
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Delete physical file
    if file_record.file_path and os.path.exists(file_record.file_path):
        try:
            os.remove(file_record.file_path)
        except Exception as e:
            print(f"Warning: Could not delete file {file_record.file_path}: {e}")
    
    # Delete database record
    db.delete(file_record)
    db.commit()
    
    return {"message": f"File {file_id} deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
