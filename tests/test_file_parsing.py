import pytest
import pandas as pd
import tempfile
import os
from app.tasks import parse_file
from app.models import FileRecord
from app.database import SessionLocal

def test_csv_parsing():
    """Test CSV file parsing"""
    # Create a temporary CSV file
    csv_content = "name,age,city\nJohn,25,New York\nJane,30,Los Angeles"
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        temp_path = f.name
    
    try:
        # Create a mock file record
        db = SessionLocal()
        file_record = FileRecord(
            filename="test.csv",
            original_filename="test.csv",
            file_path=temp_path,
            file_size=len(csv_content),
            mime_type="text/csv",
            status="processing"
        )
        db.add(file_record)
        db.commit()
        db.refresh(file_record)
        
        # Test parsing
        result = parse_file(file_record.id, temp_path, "text/csv")
        
        # Verify result
        assert result["status"] == "success"
        
        # Check database record
        db.refresh(file_record)
        assert file_record.status == "ready"
        assert file_record.progress == 100.0
        assert file_record.parsed_content is not None
        assert file_record.parsed_content["type"] == "csv"
        assert file_record.parsed_content["rows"] == 2
        
        db.close()
        
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.unlink(temp_path)

def test_excel_parsing():
    """Test Excel file parsing"""
    # Create a temporary Excel file
    df = pd.DataFrame({
        'name': ['John', 'Jane'],
        'age': [25, 30],
        'city': ['New York', 'Los Angeles']
    })
    
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
        df.to_excel(f.name, index=False)
        temp_path = f.name
    
    try:
        # Create a mock file record
        db = SessionLocal()
        file_record = FileRecord(
            filename="test.xlsx",
            original_filename="test.xlsx",
            file_path=temp_path,
            file_size=os.path.getsize(temp_path),
            mime_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            status="processing"
        )
        db.add(file_record)
        db.commit()
        db.refresh(file_record)
        
        # Test parsing
        result = parse_file(file_record.id, temp_path, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        
        # Verify result
        assert result["status"] == "success"
        
        # Check database record
        db.refresh(file_record)
        assert file_record.status == "ready"
        assert file_record.progress == 100.0
        assert file_record.parsed_content is not None
        assert file_record.parsed_content["type"] == "excel"
        
        db.close()
        
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.unlink(temp_path)

def test_unsupported_file_type():
    """Test parsing unsupported file type"""
    # Create a temporary text file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("This is a text file")
        temp_path = f.name
    
    try:
        # Create a mock file record
        db = SessionLocal()
        file_record = FileRecord(
            filename="test.txt",
            original_filename="test.txt",
            file_path=temp_path,
            file_size=os.path.getsize(temp_path),
            mime_type="text/plain",
            status="processing"
        )
        db.add(file_record)
        db.commit()
        db.refresh(file_record)
        
        # Test parsing
        result = parse_file(file_record.id, temp_path, "text/plain")
        
        # Verify result
        assert result["status"] == "success"
        
        # Check database record
        db.refresh(file_record)
        assert file_record.status == "ready"
        assert file_record.parsed_content["type"] == "unsupported"
        
        db.close()
        
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.unlink(temp_path)
