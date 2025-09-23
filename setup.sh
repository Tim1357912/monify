#!/bin/bash

# Family Finance Management App Setup Script
# This script sets up the complete development environment

echo "🚀 Setting up Family Finance Management App..."

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ Please edit .env file with your actual configuration values"
fi

# Setup Backend
echo "🔧 Setting up Backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🐍 Creating Python virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate  # For Unix/Linux/Mac
# For Windows: venv\Scripts\activate

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Run database migrations (when Alembic is set up)
echo "🗄️  Setting up database..."
# alembic upgrade head

cd ..

# Setup Mobile App
echo "📱 Setting up Mobile App..."
cd mobile

# Check if Flutter is installed
if ! command -v flutter &> /dev/null; then
    echo "❌ Flutter is not installed. Please install Flutter first:"
    echo "   https://docs.flutter.dev/get-started/install"
    echo "   After installation, run: flutter doctor"
else
    echo "✅ Flutter is installed"
    
    # Get Flutter dependencies
    echo "📦 Getting Flutter dependencies..."
    flutter pub get
    
    # Run Flutter doctor
    echo "🔍 Running Flutter doctor..."
    flutter doctor
fi

cd ..

# Setup with Docker (optional)
echo "🐳 Docker setup available..."
echo "To run with Docker:"
echo "  docker-compose up -d"
echo ""
echo "To run without Docker:"
echo "  Backend: cd backend && uvicorn app.main:app --reload"
echo "  Mobile: cd mobile && flutter run"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📚 Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Start PostgreSQL database"
echo "3. Run backend: cd backend && uvicorn app.main:app --reload"
echo "4. Run mobile app: cd mobile && flutter run"
echo ""
echo "📖 Visit http://localhost:8000/docs for API documentation"