@echo off
REM Quick Start Script for SmartRecruit AI Backend

echo ========================================
echo SmartRecruit AI - Backend Quick Start
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Check if requirements are installed
echo Checking dependencies...
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic pydantic==2.5.0 pydantic-settings python-jose passlib python-multipart PyPDF2 python-docx spacy sentence-transformers scikit-learn google-generativeai python-dotenv httpx pandas numpy aiofiles
    echo.
    echo Installing spaCy language model...
    pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl
    echo.
)

REM Check if .env exists
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and configure it.
    echo.
    pause
    exit /b 1
)

echo ========================================
echo Starting FastAPI server...
echo ========================================
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.

REM Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
