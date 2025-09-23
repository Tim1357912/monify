# Family Finance Management App - Development Guide

## 🏗️ Project Structure

### Backend (FastAPI)
```
backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── endpoints/
│   │   │   │   ├── ai.py          # AI features (enhanced)
│   │   │   │   ├── auth.py
│   │   │   │   ├── budgets.py
│   │   │   │   ├── goals.py
│   │   │   │   ├── loans.py
│   │   │   │   ├── reports.py
│   │   │   │   ├── transactions.py
│   │   │   │   └── users.py
│   │   │   └── router.py
│   │   ├── core/
│   │   │   ├── config.py          # Configuration with OpenAI support
│   │   │   ├── database.py
│   │   │   ├── exceptions.py
│   │   │   ├── init_db.py
│   │   │   ├── middleware.py
│   │   │   └── security.py
│   │   ├── schemas/
│   │   │   ├── auth.py
│   │   │   ├── budget.py
│   │   │   ├── goal.py
│   │   │   ├── loan.py
│   │   │   ├── transaction.py
│   │   │   └── user.py
│   │   ├── services/
│   │   │   ├── base.py
│   │   │   ├── budget.py
│   │   │   ├── goal.py
│   │   │   ├── loan.py
│   │   │   ├── report.py
│   │   │   ├── transaction.py
│   │   │   └── user.py
│   │   └── main.py
│   ├── Dockerfile
│   ├── init.sql
│   ├── requirements.txt
│   ├── start_server.py
│   └── test_*.py
```

### Mobile App (Flutter)
```
mobile/
│   ├── lib/
│   │   ├── core/
│   │   │   ├── models/
│   │   │   ├── theme/
│   │   │   └── utils/
│   │   ├── providers/
│   │   ├── screens/
│   │   │   ├── auth/
│   │   │   ├── sections/
│   │   │   │   ├── ai_chat_screen.dart      # New AI chat screen
│   │   │   │   ├── budgets_screen.dart
│   │   │   │   ├── cashflow_screen.dart     # New cashflow prediction screen
│   │   │   │   ├── dashboard_screen.dart
│   │   │   │   ├── goals_screen.dart
│   │   │   │   ├── profile_screen.dart
│   │   │   │   ├── reports_screen.dart      # New reports screen
│   │   │   │   └── transactions_screen.dart
│   │   │   └── home_screen.dart            # Updated navigation
│   │   ├── services/
│   │   │   ├── ai_service.dart             # Enhanced AI service
│   │   │   ├── api_service.dart
│   │   │   ├── local_db.dart
│   │   │   ├── sync_service.dart
│   │   │   └── transaction_repository.dart
│   │   └── main.dart
│   ├── test/
│   ├── web/
│   └── pubspec.yaml
```

## 🚀 Getting Started

### Prerequisites
- Flutter SDK 3.x
- Python 3.9+
- PostgreSQL 14+ (optional)

### Setup

1. **Clone the repository:**
```bash
git clone <repository-url>
cd "Money Management 2"
```

2. **Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
```

3. **Mobile App Setup:**
```bash
cd mobile
flutter pub get
```

### Environment Configuration

#### Backend Environment Variables
Create a `.env` file in the `backend/` directory:
```env
# Database
DATABASE_URL=sqlite+aiosqlite:///./family_finance.db

# Security
SECRET_KEY=your-super-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI (Optional for enhanced AI features)
OPENAI_API_KEY=your-openai-api-key-here

# Redis (Optional)
REDIS_URL=redis://localhost:6379/0
```

#### Mobile Environment
No special environment configuration needed for the mobile app.

## ▶️ Running the Application

### Backend
```bash
cd backend
python start_server.py
```
The API will be available at `http://localhost:8000`

### Mobile App
```bash
cd mobile
flutter run
```

For web development:
```bash
flutter run -d chrome
```

## 🔧 Development Workflow

### Backend Development
1. Make changes to the Python files in `backend/app/`
2. The server automatically reloads with `uvicorn --reload`
3. API documentation available at `http://localhost:8000/docs`

### Mobile Development
1. Make changes to Dart files in `mobile/lib/`
2. Hot reload automatically updates the app during development
3. Use `flutter pub get` after adding new dependencies

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest
```

### Mobile Testing
```bash
cd mobile
flutter test
```

## 🌐 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout

### Core Resources
- `GET/POST/PUT/DELETE /api/v1/transactions` - Transaction management
- `GET/POST/PUT/DELETE /api/v1/budgets` - Budget management
- `GET/POST/PUT/DELETE /api/v1/goals` - Savings goal management
- `GET/POST/PUT/DELETE /api/v1/loans` - Loan management
- `GET /api/v1/users/me` - Current user profile

### Reports & Analytics
- `GET /api/v1/reports/summary` - Financial summary
- `GET /api/v1/reports/budgets` - Budget progress
- `GET /api/v1/reports/goals` - Goals progress
- `GET /api/v1/reports/loans` - Loans summary
- `GET /api/v1/reports/insights` - AI-powered insights
- `GET /api/v1/reports/export` - Export reports (PDF/Excel)

### AI Features
- `POST /api/v1/ai/categorize` - Auto-categorize transactions
- `POST /api/v1/ai/chat` - AI chatbot
- `GET /api/v1/ai/predict-cashflow` - Cashflow prediction
- `GET /api/v1/ai/insights` - Personalized financial insights

## 🤖 AI Features Development

### OpenAI Integration
The app uses OpenAI GPT-3.5 Turbo for enhanced AI features:
1. Transaction categorization
2. Chatbot responses
3. Cashflow predictions
4. Financial insights

To enable OpenAI features:
1. Get an API key from [OpenAI](https://platform.openai.com/)
2. Set the `OPENAI_API_KEY` environment variable

### Fallback Mechanisms
All AI features include fallback mechanisms:
- Rule-based categorization when OpenAI is not available
- Default responses for chatbot
- Simplified algorithms for predictions

## 📱 Mobile App Development

### State Management
- Uses Provider for state management
- AuthProvider for authentication state
- Repository pattern for data access

### Database
- Local SQLite with SQLCipher encryption
- Offline-first architecture
- Sync with backend when online

### UI Components
- Material Design 3 (Material You) theming
- Responsive design for all screen sizes
- Custom widgets for consistent UX

## 🛠️ Troubleshooting

### Common Issues

1. **Database Connection Issues**
   - Ensure PostgreSQL is running (if using PostgreSQL)
   - Check DATABASE_URL in .env file
   - Verify database credentials

2. **Authentication Errors**
   - Check SECRET_KEY in .env file
   - Verify token expiration settings
   - Clear app data/cache on mobile

3. **API Connection Issues**
   - Verify backend server is running
   - Check API base URL in mobile app
   - Ensure network connectivity

4. **AI Feature Issues**
   - Verify OPENAI_API_KEY is set correctly
   - Check OpenAI API status
   - Ensure proper internet connectivity

### Project Structure Details

#### Backend Structure
- `api/v1/endpoints/` - REST API endpoint handlers
- `core/` - Core utilities, config, security
- `schemas/` - Pydantic data models
- `services/` - Business logic layer
- `models/` - Database models
- `main.py` - Application entry point

#### Mobile Structure
- `core/` - Core models, theme, utilities
- `providers/` - State management providers
- `screens/` - UI screens and components
- `services/` - API and database services
- `main.dart` - App entry point

## 📦 Dependencies

### Backend Dependencies
Key dependencies are listed in `backend/requirements.txt`:
- FastAPI - Web framework
- SQLAlchemy - ORM
- Pydantic - Data validation
- OpenAI - AI features
- Uvicorn - ASGI server

### Mobile Dependencies
Key dependencies are listed in `mobile/pubspec.yaml`:
- Flutter - UI framework
- Provider - State management
- http - HTTP client
- sqflite_sqlcipher - Encrypted database
- fl_chart - Data visualization

## 🚀 Deployment

### Backend Deployment
1. Set production environment variables
2. Use Docker for containerization:
   ```bash
   cd backend
   docker build -t family-finance-backend .
   docker run -p 8000:8000 family-finance-backend
   ```

### Mobile Deployment
1. Build for target platforms:
   ```bash
   cd mobile
   flutter build apk      # Android
   flutter build ios      # iOS (macOS only)
   flutter build web      # Web
   ```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Flutter Documentation](https://flutter.dev/docs)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is for educational purposes as part of the KP (Kerja Praktek) program.