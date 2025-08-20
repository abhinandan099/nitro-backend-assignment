import os
import uuid
import shutil
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import get_db, engine, Base
from models import FileRecord, UploadProgress, FileStatus
from schemas import (
    FileUploadResponse, FileProgressResponse, FileMetadata, 
    FileContentResponse, FileListResponse
)
from tasks import parse_file
from config import settings
import json

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="File Parser CRUD API",
    description="API for uploading, parsing, and managing files with progress tracking",
    version="1.0.0"
)

@app.post("/files", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate file size
    if file.size > settings.max_file_size:
        raise HTTPException(status_code=413, detail="File too large")
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{file_id}{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    
    # Save file to disk
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create file record
    file_record = FileRecord(
        id=file_id,
        filename=unique_filename,
        original_filename=file.filename,
        file_size=file.size,
        content_type=file.content_type,
        file_path=file_path,
        status=FileStatus.UPLOADING
    )
    
    # Create progress record
    progress_record = UploadProgress(
        file_id=file_id,
        progress=100,  # Upload complete
        status=FileStatus.PROCESSING
    )
    
    db.add(file_record)
    db.add(progress_record)
    db.commit()
    
    # Start background parsing task
    parse_file.delay(file_id)
    
    return FileUploadResponse(
        file_id=file_id,
        filename=file.filename,
        status=FileStatus.PROCESSING,
        message="File uploaded successfully. Processing started."
    )

@app.get("/files/{file_id}/progress", response_model=FileProgressResponse)
async def get_file_progress(file_id: str, db: Session = Depends(get_db)):
    progress_record = db.query(UploadProgress).filter(UploadProgress.file_id == file_id).first()
    
    if not progress_record:
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileProgressResponse(
        file_id=file_id,
        status=progress_record.status,
        progress=progress_record.progress
    )

@app.get("/files/{file_id}", response_model=FileContentResponse)
async def get_file_content(file_id: str, db: Session = Depends(get_db)):
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
    
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    
    if file_record.status == FileStatus.READY:
        parsed_content = json.loads(file_record.parsed_content) if file_record.parsed_content else None
        return FileContentResponse(
            file_id=file_id,
            filename=file_record.original_filename,
            status=file_record.status,
            parsed_content=parsed_content
        )
    elif file_record.status == FileStatus.FAILED:
        return FileContentResponse(
            file_id=file_id,
            filename=file_record.original_filename,
            status=file_record.status,
            message=f"File processing failed: {file_record.error_message}"
        )
    else:
        return FileContentResponse(
            file_id=file_id,
            filename=file_record.original_filename,
            status=file_record.status,
            message="File upload or processing in progress. Please try again later."
        )

@app.get("/files", response_model=FileListResponse)
async def list_files(db: Session = Depends(get_db)):
    files = db.query(FileRecord).all()
    
    file_metadata = [
        FileMetadata(
            id=str(file.id),
            filename=file.original_filename,
            original_filename=file.original_filename,
            file_size=file.file_size,
            content_type=file.content_type,
            status=file.status,
            created_at=file.created_at,
            updated_at=file.updated_at,
            error_message=file.error_message
        )
        for file in files
    ]
    
    return FileListResponse(files=file_metadata, total=len(file_metadata))

@app.delete("/files/{file_id}")
async def delete_file(file_id: str, db: Session = Depends(get_db)):
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
    
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Delete file from disk
    if file_record.file_path and os.path.exists(file_record.file_path):
        os.remove(file_record.file_path)
    
    # Delete progress record
    progress_record = db.query(UploadProgress).filter(UploadProgress.file_id == file_id).first()
    if progress_record:
        db.delete(progress_record)
    
    # Delete file record
    db.delete(file_record)
    db.commit()
    
    return {"message": "File deleted successfully"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "File Parser API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
