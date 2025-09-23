@echo off
REM Family Finance Management App Setup Script for Windows
REM This script sets up the complete development environment

echo 🚀 Setting up Family Finance Management App...

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file...
    copy .env.example .env
    echo ✅ Please edit .env file with your actual configuration values
)

REM Setup Backend
echo 🔧 Setting up Backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo 🐍 Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate

REM Install Python dependencies
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Run database migrations (when Alembic is set up)
echo 🗄️  Setting up database...
REM alembic upgrade head

cd ..

REM Setup Mobile App
echo 📱 Setting up Mobile App...
cd mobile

REM Check if Flutter is installed
flutter --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Flutter is not installed. Please install Flutter first:
    echo    https://docs.flutter.dev/get-started/install
    echo    After installation, run: flutter doctor
) else (
    echo ✅ Flutter is installed
    
    REM Get Flutter dependencies
    echo 📦 Getting Flutter dependencies...
    flutter pub get
    
    REM Run Flutter doctor
    echo 🔍 Running Flutter doctor...
    flutter doctor
)

cd ..

REM Setup with Docker (optional)
echo 🐳 Docker setup available...
echo To run with Docker:
echo   docker-compose up -d
echo.
echo To run without Docker:
echo   Backend: cd backend ^&^& uvicorn app.main:app --reload
echo   Mobile: cd mobile ^&^& flutter run

echo.
echo 🎉 Setup complete!
echo.
echo 📚 Next steps:
echo 1. Edit .env file with your configuration
echo 2. Start PostgreSQL database
echo 3. Run backend: cd backend ^&^& uvicorn app.main:app --reload
echo 4. Run mobile app: cd mobile ^&^& flutter run
echo.
echo 📖 Visit http://localhost:8000/docs for API documentation

pause