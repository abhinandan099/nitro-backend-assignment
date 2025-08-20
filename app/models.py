from sqlalchemy import Column, Integer, String, DateTime, Text, LargeBinary, Float, JSON
from sqlalchemy.sql import func
from app.database import Base
import uuid

class FileRecord(Base):
    __tablename__ = "files"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=True)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    status = Column(String, default="uploading")  # uploading, processing, ready, failed
    progress = Column(Float, default=0.0)
    parsed_content = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
