import os
import pandas as pd
import PyPDF2
from celery import current_task
from sqlalchemy.orm import Session
from app.celery_app import celery_app
from app.database import SessionLocal
from app.models import FileRecord
import json
import time

@celery_app.task(bind=True)
def parse_file(self, file_id: str, file_path: str, mime_type: str):
    """Background task to parse uploaded files"""
    db = SessionLocal()
    
    try:
        # Get file record
        file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
        if not file_record:
            raise Exception("File record not found")
        
        # Update status to processing
        file_record.status = "processing"
        file_record.progress = 10.0
        db.commit()
        
        # Simulate processing time for demo
        time.sleep(2)
        
        parsed_content = None
        
        if mime_type in ["text/csv", "application/csv"]:
            # Parse CSV
            file_record.progress = 30.0
            db.commit()
            
            df = pd.read_csv(file_path)
            parsed_content = {
                "type": "csv",
                "rows": len(df),
                "columns": list(df.columns),
                "data": df.to_dict(orient="records")[:100]  # Limit to first 100 rows
            }
            
        elif mime_type in ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/vnd.ms-excel"]:
            # Parse Excel
            file_record.progress = 30.0
            db.commit()
            
            df = pd.read_excel(file_path)
            parsed_content = {
                "type": "excel",
                "rows": len(df),
                "columns": list(df.columns),
                "data": df.to_dict(orient="records")[:100]  # Limit to first 100 rows
            }
            
        elif mime_type == "application/pdf":
            # Parse PDF
            file_record.progress = 30.0
            db.commit()
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_content = ""
                for page in pdf_reader.pages:
                    text_content += page.extract_text() + "\n"
                
                parsed_content = {
                    "type": "pdf",
                    "pages": len(pdf_reader.pages),
                    "text": text_content[:5000]  # Limit text length
                }
        
        else:
            # Unsupported file type
            parsed_content = {
                "type": "unsupported",
                "message": f"File type {mime_type} is not supported for parsing"
            }
        
        # Update progress
        file_record.progress = 80.0
        db.commit()
        time.sleep(1)
        
        # Save parsed content and mark as ready
        file_record.parsed_content = parsed_content
        file_record.status = "ready"
        file_record.progress = 100.0
        db.commit()
        
        return {"status": "success", "file_id": file_id}
        
    except Exception as e:
        # Mark as failed
        file_record.status = "failed"
        file_record.error_message = str(e)
        file_record.progress = 0.0
        db.commit()
        raise e
        
    finally:
        db.close()
