# File Parser CRUD API

A comprehensive backend application that supports uploading, storing, parsing, and retrieving files with real-time progress tracking for large uploads.

## Features

- **File Upload API** with progress tracking
- **Asynchronous file parsing** for CSV, Excel, and PDF files
- **Real-time progress monitoring** via REST API
- **Complete CRUD operations** for file management
- **Background task processing** using Celery
- **PostgreSQL database** with SQLAlchemy ORM
- **Docker containerization** for easy deployment
- **Comprehensive testing** with pytest

## Quick Start

### Using Docker (Recommended)

1. **Clone and navigate to the project:**
   \`\`\`bash
   cd file-parser-crud
   \`\`\`

2. **Start all services:**
   \`\`\`bash
   docker-compose up -d
   \`\`\`

3. **Access the API:**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

### Manual Setup

1. **Install dependencies:**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

2. **Start PostgreSQL and Redis:**
   \`\`\`bash
   # PostgreSQL
   docker run -d --name postgres -e POSTGRES_DB=fileparser -e POSTGRES_USER=user -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15
   
   # Redis
   docker run -d --name redis -p 6379:6379 redis:7-alpine
   \`\`\`

3. **Start Celery worker:**
   \`\`\`bash
   celery -A celery_app worker --loglevel=info --queues=file_parsing
   \`\`\`

4. **Start the API server:**
   \`\`\`bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   \`\`\`

## API Endpoints

### 1. Upload File
\`\`\`http
POST /files
Content-Type: multipart/form-data

file: [binary file data]
\`\`\`

**Response:**
\`\`\`json
{
  "file_id": "uuid",
  "filename": "example.csv",
  "status": "processing",
  "message": "File uploaded successfully. Processing started."
}
\`\`\`

### 2. Get Upload Progress
\`\`\`http
GET /files/{file_id}/progress
\`\`\`

**Response:**
\`\`\`json
{
  "file_id": "uuid",
  "status": "processing",
  "progress": 42
}
\`\`\`

### 3. Get File Content
\`\`\`http
GET /files/{file_id}
\`\`\`

**Response (when ready):**
\`\`\`json
{
  "file_id": "uuid",
  "filename": "example.csv",
  "status": "ready",
  "parsed_content": {
    "type": "csv",
    "rows": 100,
    "columns": ["name", "age", "city"],
    "data": [...]
  }
}
\`\`\`

### 4. List All Files
\`\`\`http
GET /files
\`\`\`

**Response:**
\`\`\`json
{
  "files": [
    {
      "id": "uuid",
      "filename": "example.csv",
      "file_size": 1024,
      "status": "ready",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 1
}
\`\`\`

### 5. Delete File
\`\`\`http
DELETE /files/{file_id}
\`\`\`

**Response:**
\`\`\`json
{
  "message": "File deleted successfully"
}
\`\`\`

## Supported File Types

- **CSV files** (.csv)
- **Excel files** (.xlsx, .xls)
- **PDF files** (.pdf)

## File Status Flow

1. `uploading` - File is being uploaded
2. `processing` - File is being parsed
3. `ready` - File parsing completed successfully
4. `failed` - File processing failed

## Testing

Run the test suite:
\`\`\`bash
pytest test_api.py -v
\`\`\`

## Configuration

Environment variables (see `.env` file):

- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `UPLOAD_DIR` - Directory for file storage
- `MAX_FILE_SIZE` - Maximum file size in bytes

## Architecture

- **FastAPI** - Web framework with automatic API documentation
- **SQLAlchemy** - Database ORM with PostgreSQL
- **Celery** - Background task processing
- **Redis** - Message broker and progress tracking
- **Pandas** - CSV/Excel file parsing
- **PyPDF2** - PDF text extraction

## Production Deployment

1. Update environment variables for production
2. Use a production WSGI server (included in Docker setup)
3. Configure proper database backups
4. Set up monitoring and logging
5. Use a reverse proxy (nginx) for static files

## Sample Usage

\`\`\`bash
# Upload a file
curl -X POST "http://localhost:8000/files" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.csv"

# Check progress
curl -X GET "http://localhost:8000/files/{file_id}/progress"

# Get parsed content
curl -X GET "http://localhost:8000/files/{file_id}"
\`\`\`

## License

MIT License - feel free to use this project for your applications.
