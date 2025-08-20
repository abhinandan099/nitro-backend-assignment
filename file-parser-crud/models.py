from sqlalchemy import Column, String, DateTime, Integer, Text, LargeBinary, Enum
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import uuid
from datetime import datetime
import enum

class FileStatus(str, enum.Enum):
    UPLOADING = "uploading"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"

class FileRecord(Base):
    __tablename__ = "files"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    content_type = Column(String, nullable=False)
    status = Column(Enum(FileStatus), default=FileStatus.UPLOADING)
    file_path = Column(String, nullable=True)
    file_content = Column(LargeBinary, nullable=True)
    parsed_content = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    error_message = Column(Text, nullable=True)

class UploadProgress(Base):
    __tablename__ = "upload_progress"
    
    file_id = Column(UUID(as_uuid=True), primary_key=True)
    progress = Column(Integer, default=0)
    status = Column(Enum(FileStatus), default=FileStatus.UPLOADING)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
