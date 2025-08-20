# File Parser CRUD API

A comprehensive backend application for uploading, parsing, and managing files with real-time progress tracking. Built with FastAPI, PostgreSQL, Redis, and Celery.

## Features

- **File Upload**: Support for large file uploads with progress tracking
- **File Parsing**: Automatic parsing of CSV, Excel, and PDF files
- **Progress Tracking**: Real-time progress updates for upload and processing
- **CRUD Operations**: Complete file management with list, retrieve, and delete operations
- **Asynchronous Processing**: Background file processing using Celery
- **RESTful API**: Clean and well-documented REST endpoints
- **Database Storage**: Persistent storage with PostgreSQL
- **Docker Support**: Easy deployment with Docker Compose

## Supported File Types

- **CSV Files** (`.csv`): Parsed into structured JSON with rows and columns
- **Excel Files** (`.xlsx`, `.xls`): Converted to JSON format
- **PDF Files** (`.pdf`): Text extraction from PDF documents
- **Other Files**: Stored but marked as unsupported for parsing

## Tech Stack

- **Backend Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Task Queue**: Celery with Redis broker
- **File Processing**: Pandas (CSV/Excel), PyPDF2 (PDF)
- **Containerization**: Docker & Docker Compose

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository**
   \`\`\`bash
   git clone <repository-url>
   cd file-parser-api
   \`\`\`

2. **Start all services**
   \`\`\`bash
   docker-compose up -d
   \`\`\`

3. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Manual Setup

1. **Install Dependencies**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

2. **Setup Environment**
   \`\`\`bash
   cp .env.example .env
   # Edit .env with your configuration
   \`\`\`

3. **Start PostgreSQL and Redis**
   \`\`\`bash
   # Using Docker
   docker run -d --name postgres -e POSTGRES_DB=fileparser -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15
   docker run -d --name redis -p 6379:6379 redis:7-alpine
   \`\`\`

4. **Start Celery Worker**
   \`\`\`bash
   python run_celery.py
   \`\`\`

5. **Start FastAPI Server**
   \`\`\`bash
   uvicorn app.main:app --reload
   \`\`\`

## API Endpoints

### Upload File
\`\`\`http
POST /files
Content-Type: multipart/form-data

# Form data:
file: <file_to_upload>
\`\`\`

**Response:**
\`\`\`json
{
  "file_id": "uuid-string",
  "filename": "example.csv",
  "status": "processing",
  "message": "File uploaded successfully. Processing started."
}
\`\`\`

### Get Upload Progress
\`\`\`http
GET /files/{file_id}/progress
\`\`\`

**Response:**
\`\`\`json
{
  "file_id": "uuid-string",
  "status": "processing",
  "progress": 42.5
}
\`\`\`

### Get File Content
\`\`\`http
GET /files/{file_id}
\`\`\`

**Response (Processing):**
\`\`\`json
{
  "file_id": "uuid-string",
  "filename": "example.csv",
  "status": "processing",
  "message": "File upload or processing in progress. Please try again later."
}
\`\`\`

**Response (Ready):**
\`\`\`json
{
  "file_id": "uuid-string",
  "filename": "example.csv",
  "status": "ready",
  "content": {
    "type": "csv",
    "rows": 100,
    "columns": ["name", "age", "city"],
    "data": [
      {"name": "John", "age": 25, "city": "New York"},
      {"name": "Jane", "age": 30, "city": "Los Angeles"}
    ]
  }
}
\`\`\`

### List Files
\`\`\`http
GET /files?skip=0&limit=10
\`\`\`

**Response:**
\`\`\`json
{
  "files": [
    {
      "id": "uuid-string",
      "filename": "example.csv",
      "original_filename": "example.csv",
      "file_size": 1024,
      "mime_type": "text/csv",
      "status": "ready",
      "progress": 100.0,
      "created_at": "2024-01-01T12:00:00Z"
    }
  ],
  "total": 1
}
\`\`\`

### Delete File
\`\`\`http
DELETE /files/{file_id}
\`\`\`

**Response:**
\`\`\`json
{
  "message": "File uuid-string deleted successfully"
}
\`\`\`

## File Processing Status

- **uploading**: File is being uploaded to the server
- **processing**: File is being parsed in the background
- **ready**: File has been successfully parsed and content is available
- **failed**: File processing failed (check error_message)

## Configuration

Key environment variables:

\`\`\`env
# Database
DATABASE_URL=postgresql://user:password@localhost/fileparser

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# File Storage
UPLOAD_DIR=uploads
MAX_FILE_SIZE=104857600  # 100MB

# Security
SECRET_KEY=your-secret-key-change-in-production
\`\`\`

## Testing

Run the test suite:

\`\`\`bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
\`\`\`

## Development

### Project Structure
\`\`\`
file-parser-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── config.py        # Configuration settings
│   ├── database.py      # Database connection
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── tasks.py         # Celery tasks
│   └── celery_app.py    # Celery configuration
├── tests/
│   ├── __init__.py
│   ├── conftest.py      # Test configuration
│   ├── test_api.py      # API endpoint tests
│   └── test_file_parsing.py  # File parsing tests
├── uploads/             # File storage directory
├── requirements.txt     # Python dependencies
├── Dockerfile          # Docker configuration
├── docker-compose.yml  # Multi-service setup
└── README.md           # This file
\`\`\`

### Adding New File Types

To add support for new file types:

1. **Update the parser in `app/tasks.py`**:
   \`\`\`python
   elif mime_type == "your/mime-type":
       # Add parsing logic
       parsed_content = {
           "type": "your_type",
           "data": your_parsed_data
       }
   \`\`\`

2. **Add tests in `tests/test_file_parsing.py`**

3. **Update documentation**

## Production Deployment

### Security Considerations

1. **Change default secrets**:
   \`\`\`env
   SECRET_KEY=your-production-secret-key
   \`\`\`

2. **Use environment-specific database URLs**

3. **Configure file size limits**:
   \`\`\`env
   MAX_FILE_SIZE=104857600  # Adjust as needed
   \`\`\`

4. **Set up proper logging**

5. **Configure CORS if needed**

### Scaling

- **Horizontal scaling**: Run multiple Celery workers
- **Database**: Use connection pooling and read replicas
- **File storage**: Consider cloud storage (S3, GCS) for production
- **Monitoring**: Add health checks and metrics

## Troubleshooting

### Common Issues

1. **Celery worker not starting**:
   - Check Redis connection
   - Verify CELERY_BROKER_URL configuration

2. **File upload fails**:
   - Check file size limits
   - Verify upload directory permissions

3. **Database connection errors**:
   - Verify DATABASE_URL format
   - Check PostgreSQL service status

### Logs

- **FastAPI logs**: Check application output
- **Celery logs**: Monitor worker output
- **Database logs**: Check PostgreSQL logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License.
