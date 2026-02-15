# FastAPI Template

A FastAPI template with a clean architecture following the controller-service-query pattern, similar to Express.js structure.

## Project Structure

```
app/
├── controllers/          # HTTP request handlers
│   └── chat_controller.py
├── services/            # Business logic implementation
│   └── chat_implementation.py
├── queries/             # Database operations
│   └── chat_queries.py
├── routes/              # API route definitions
│   └── chat_routes.py
├── models/              # Pydantic schemas
│   └── schemas.py
├── utils/               # Utility classes and helpers
│   ├── response_service.py
│   └── constants.py
├── config.py           # Application configuration
└── main.py             # FastAPI application entry point
```

## Features

- **Response Service**: Standardized API response format with metadata and payload
- **Controller Layer**: Handles HTTP requests and extracts user data
- **Service Layer**: Contains business logic implementation
- **Query Layer**: Database operations abstraction
- **Routes**: FastAPI route definitions with automatic documentation
- **Type Safety**: Pydantic models for request/response validation

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the root directory:

```env
APP_NAME=FastAPI Template
APP_VERSION=1.0.0
DEBUG=True
DATABASE_URL=your_database_url
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=fastapi_db
SECRET_KEY=your-secret-key-change-in-production
```

## Running the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`