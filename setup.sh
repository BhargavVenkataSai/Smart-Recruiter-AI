#!/bin/bash

# SmartRecruit AI - Quick Setup Script

echo "🚀 Setting up SmartRecruit AI..."

# Create .env file from example if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please update .env with your Gemini API key!"
fi

# Create .env for frontend
if [ ! -f frontend/.env ]; then
    echo "📝 Creating frontend/.env file..."
    cp frontend/.env.example frontend/.env
fi

# Create uploads directory
mkdir -p backend/uploads

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update backend/.env with your GEMINI_API_KEY"
echo "2. Run: docker-compose up --build"
echo "3. Access the app at http://localhost:5173"
echo ""
echo "Or run without Docker:"
echo "Backend: cd backend && pip install -r requirements.txt && python -m spacy download en_core_web_sm && uvicorn app.main:app --reload"
echo "Frontend: cd frontend && npm install && npm run dev"
