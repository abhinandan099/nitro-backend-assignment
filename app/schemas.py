from pydantic import BaseModel
from typing import Optional, Any, List
from datetime import datetime

class FileUploadResponse(BaseModel):
    file_id: str
    filename: str
    status: str
    message: str

class FileProgressResponse(BaseModel):
    file_id: str
    status: str
    progress: float

class FileContentResponse(BaseModel):
    file_id: str
    filename: str
    status: str
    content: Optional[Any] = None
    message: Optional[str] = None

class FileListItem(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    status: str
    progress: float
    created_at: datetime
    
class FileListResponse(BaseModel):
    files: List[FileListItem]
    total: int

class ErrorResponse(BaseModel):
    error: str
    message: str
