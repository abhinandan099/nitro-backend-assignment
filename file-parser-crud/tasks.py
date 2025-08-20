import os
import json
import pandas as pd
import PyPDF2
from celery import current_task
from celery_app import celery_app
from database import SessionLocal
from models import FileRecord, UploadProgress, FileStatus
import time
import traceback

@celery_app.task(bind=True)
def parse_file(self, file_id: str):
    db = SessionLocal()
    try:
        # Get file record
        file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
        if not file_record:
            raise Exception(f"File with id {file_id} not found")
        
        # Update status to processing
        file_record.status = FileStatus.PROCESSING
        progress_record = db.query(UploadProgress).filter(UploadProgress.file_id == file_id).first()
        if progress_record:
            progress_record.status = FileStatus.PROCESSING
            progress_record.progress = 10
        db.commit()
        
        # Simulate processing time for demo
        time.sleep(2)
        
        # Parse file based on content type
        parsed_data = None
        file_path = file_record.file_path
        
        if file_record.content_type == "text/csv":
            parsed_data = parse_csv(file_path)
        elif file_record.content_type in ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/vnd.ms-excel"]:
            parsed_data = parse_excel(file_path)
        elif file_record.content_type == "application/pdf":
            parsed_data = parse_pdf(file_path)
        else:
            raise Exception(f"Unsupported file type: {file_record.content_type}")
        
        # Update progress
        if progress_record:
            progress_record.progress = 80
        db.commit()
        
        # Store parsed content
        file_record.parsed_content = json.dumps(parsed_data)
        file_record.status = FileStatus.READY
        
        if progress_record:
            progress_record.status = FileStatus.READY
            progress_record.progress = 100
        
        db.commit()
        
    except Exception as e:
        # Handle error
        file_record.status = FileStatus.FAILED
        file_record.error_message = str(e)
        
        if progress_record:
            progress_record.status = FileStatus.FAILED
        
        db.commit()
        raise e
    finally:
        db.close()

def parse_csv(file_path: str) -> dict:
    df = pd.read_csv(file_path)
    return {
        "type": "csv",
        "rows": len(df),
        "columns": list(df.columns),
        "data": df.to_dict(orient="records")[:100]  # Limit to first 100 rows
    }

def parse_excel(file_path: str) -> dict:
    df = pd.read_excel(file_path)
    return {
        "type": "excel",
        "rows": len(df),
        "columns": list(df.columns),
        "data": df.to_dict(orient="records")[:100]  # Limit to first 100 rows
    }

def parse_pdf(file_path: str) -> dict:
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        text_content = ""
        for page in pdf_reader.pages:
            text_content += page.extract_text() + "\n"
    
    return {
        "type": "pdf",
        "pages": len(pdf_reader.pages),
        "text_content": text_content[:5000]  # Limit to first 5000 characters
    }
