from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from models import FileStatus
import uuid

class FileUploadResponse(BaseModel):
    file_id: str
    filename: str
    status: FileStatus
    message: str

class FileProgressResponse(BaseModel):
    file_id: str
    status: FileStatus
    progress: int

class FileMetadata(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_size: int
    content_type: str
    status: FileStatus
    created_at: datetime
    updated_at: datetime
    error_message: Optional[str] = None

class FileContentResponse(BaseModel):
    file_id: str
    filename: str
    status: FileStatus
    parsed_content: Optional[dict] = None
    message: Optional[str] = None

class FileListResponse(BaseModel):
    files: list[FileMetadata]
    total: int
