# Family Finance Management App - Development Guide

## 🚀 Quick Start

### Prerequisites
- **Flutter SDK 3.10+** - [Installation Guide](https://docs.flutter.dev/get-started/install)
- **Python 3.9+** - [Download Python](https://www.python.org/downloads/)
- **PostgreSQL 14+** - [Download PostgreSQL](https://www.postgresql.org/download/)
- **Docker** (optional) - [Install Docker](https://docs.docker.com/get-docker/)

### Setup Instructions

#### Option 1: Automated Setup
```bash
# For Unix/Linux/Mac
chmod +x setup.sh
./setup.sh

# For Windows
setup.bat
```

#### Option 2: Manual Setup

**1. Clone and Setup Environment**
```bash
git clone <repository-url>
cd "Money Management 2"
cp .env.example .env
# Edit .env with your configuration
```

**2. Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Unix/Mac
# or
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

**3. Mobile App Setup**
```bash
cd mobile
flutter pub get
flutter doctor  # Check for issues
```

**4. Database Setup**
```bash
# Start PostgreSQL and run:
createdb family_finance
psql family_finance < backend/init.sql
```

### Running the Application

#### With Docker
```bash
docker-compose up -d
```

#### Without Docker
```bash
# Terminal 1: Start backend
cd backend
uvicorn app.main:app --reload

# Terminal 2: Start mobile app
cd mobile
flutter run
```

## 📚 Project Structure

```
├── mobile/                 # Flutter mobile app
│   ├── lib/
│   │   ├── core/          # Core utilities, config, models
│   │   ├── presentation/  # UI screens, widgets, providers
│   │   └── main.dart      # App entry point
│   └── pubspec.yaml       # Flutter dependencies
├── backend/               # FastAPI backend
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Configuration, database, security
│   │   ├── models/       # Database models
│   │   ├── schemas/      # Pydantic schemas
│   │   └── services/     # Business logic
│   └── requirements.txt   # Python dependencies
└── docs/                 # Documentation
```

## 🔧 Configuration

### Environment Variables
Edit `.env` file with your settings:

```env
# Database
DATABASE_URL=postgresql://finance_user:finance_password@localhost:5432/family_finance

# JWT
JWT_SECRET_KEY=your-super-secret-key

# AI Features
OPENAI_API_KEY=your-openai-api-key

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## 🎯 Features Implementation Status

### ✅ Completed Core Features
- [x] Project structure and configuration
- [x] Database models (Users, Transactions, Budgets, Goals, Loans)
- [x] Authentication system (JWT-based)
- [x] Basic API endpoints
- [x] Flutter app foundation
- [x] Offline-first architecture foundation
- [x] Material Design 3 theming

### 🚧 To Be Implemented
- [ ] Complete CRUD operations for all entities
- [ ] AI-powered transaction categorization
- [ ] Real-time sync between offline/online
- [ ] Push notifications
- [ ] File upload for receipts
- [ ] Export to PDF/Excel
- [ ] Advanced analytics and charts
- [ ] Biometric authentication
- [ ] Multi-currency support

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Flutter tests
cd mobile
flutter test
```

## 📱 Mobile App Features

### Authentication
- Login/Register with email
- JWT token management
- Biometric authentication (planned)

### Dashboard
- Financial summary cards
- Recent transactions
- Budget overview
- Goals progress

### Transactions
- Add/edit/delete transactions
- Category management
- Receipt photo capture
- Offline support

### Budget Management
- Monthly budget setting
- Category-wise budgets
- Spending alerts

### Goals & Savings
- Savings goal creation
- Progress tracking
- Achievement notifications

### Reports & Analytics
- Monthly/yearly reports
- Category-wise analysis
- Export functionality

## 🔒 Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Encrypted local storage
- TLS/SSL for API communication
- Role-based access control

## 🚀 Deployment

### Backend Deployment
```bash
# Using Docker
docker build -t family-finance-backend ./backend
docker run -p 8000:8000 family-finance-backend

# Using cloud platforms (Heroku, Railway, etc.)
# Follow platform-specific deployment guides
```

### Mobile App Deployment
```bash
# Android
flutter build apk --release
flutter build appbundle --release

# iOS
flutter build ios --release
```

## 📄 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh token

#### Transactions
- `GET /api/v1/transactions` - Get user transactions
- `POST /api/v1/transactions` - Create transaction
- `PUT /api/v1/transactions/{id}` - Update transaction
- `DELETE /api/v1/transactions/{id}` - Delete transaction

#### Budgets
- `GET /api/v1/budgets` - Get user budgets
- `POST /api/v1/budgets` - Create budget

#### Goals
- `GET /api/v1/goals` - Get user goals
- `POST /api/v1/goals` - Create goal

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📞 Support

For questions or issues:
1. Check the documentation
2. Search existing issues
3. Create a new issue with detailed description

## 📄 License

This project is for educational purposes as part of KP (Kerja Praktek) program.

---

**Happy coding! 🎉**