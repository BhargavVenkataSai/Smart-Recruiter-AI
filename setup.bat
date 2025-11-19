@echo off
REM SmartRecruit AI - Quick Setup Script for Windows

echo 🚀 Setting up SmartRecruit AI...

REM Create .env file from example if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file...
    copy .env.example .env
    echo ⚠️  Please update .env with your Gemini API key!
)

REM Create .env for frontend
if not exist frontend\.env (
    echo 📝 Creating frontend\.env file...
    copy frontend\.env.example frontend\.env
)

REM Create uploads directory
if not exist backend\uploads mkdir backend\uploads

echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Update .env with your GEMINI_API_KEY
echo 2. Run: docker-compose up --build
echo 3. Access the app at http://localhost:5173
echo.
echo Or run without Docker:
echo Backend: cd backend ^&^& pip install -r requirements.txt ^&^& python -m spacy download en_core_web_sm ^&^& uvicorn app.main:app --reload
echo Frontend: cd frontend ^&^& npm install ^&^& npm run dev

pause
