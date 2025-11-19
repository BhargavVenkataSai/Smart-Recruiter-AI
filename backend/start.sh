#!/bin/bash
# Quick Start Script for SmartRecruit AI Backend

echo "========================================"
echo "SmartRecruit AI - Backend Quick Start"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Check if requirements are installed
echo "Checking dependencies..."
python -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic pydantic==2.5.0 pydantic-settings python-jose passlib python-multipart PyPDF2 python-docx spacy sentence-transformers scikit-learn google-generativeai python-dotenv httpx pandas numpy aiofiles
    echo ""
    echo "Installing spaCy language model..."
    pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl
    echo ""
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "WARNING: .env file not found!"
    echo "Please copy .env.example to .env and configure it."
    echo ""
    exit 1
fi

echo "========================================"
echo "Starting FastAPI server..."
echo "========================================"
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
