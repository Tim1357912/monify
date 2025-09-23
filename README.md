# Family Finance Management App

A comprehensive family finance management application with offline-first architecture, AI-powered insights, and cross-platform support.

## 🌟 Features

### Core Functionality
- **Multi-user Family Management** - Admin/Member roles for family financial oversight
- **Transaction Tracking** - Income and expense recording with category management
- **Budget Planning** - Monthly budget allocation by category with progress tracking
- **Savings Goals** - Goal setting with target amounts and deadline tracking
- **Loan Management** - Debt and receivable tracking with status management
- **Real-time Analytics** - Interactive charts and comprehensive financial reports

### 🤖 AI-Powered Features
- **Auto-categorization** - Automatically categorizes transactions based on description using rule-based and OpenAI-powered algorithms
- **Cashflow Prediction** - Predicts future cashflow based on historical data with trend analysis
- **AI Chatbot** - Natural language financial queries with personalized advice
- **Smart Insights** - Personalized financial recommendations based on spending patterns
- **Smart Notifications** - Automated alerts for budget limits and financial milestones

### 🔧 Technical Features
- **Offline-First Architecture** - Full functionality without internet using local SQLite database
- **Cloud Sync** - Automatic synchronization when online with conflict resolution
- **Cross-Platform** - Native Android and iOS apps with responsive web support
- **Encrypted Storage** - AES-256 encryption for sensitive local data
- **Role-Based Access** - Admin/Member permissions for family financial management

## 🚀 Getting Started

### Prerequisites
- Flutter SDK 3.x
- Python 3.9+
- PostgreSQL 14+ (optional, for production)

### Installation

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

### Running the Application

1. **Start the backend server:**
```bash
cd backend
python start_server.py
```
The backend will be available at http://localhost:8000

2. **Run the mobile app:**
```bash
cd mobile
flutter run
```

For web testing:
```bash
flutter run -d chrome
```

## 🏗️ Architecture

### Backend (FastAPI)
- REST API with automatic OpenAPI documentation at `/docs`
- PostgreSQL/SQLite hybrid database strategy
- JWT-based authentication with role-based access control
- AI integration via OpenAI API

### Mobile App (Flutter)
- Provider for state management
- Local SQLite with SQLCipher encryption
- Offline-first with smart sync strategy
- Material Design 3 (Material You) theming

## 🔌 API Endpoints

All core endpoints implemented. `GET /transactions` supports `month=YYYY-MM`. Reports `insights` and `export` available as placeholders.

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout

### Core Resources
- `GET/POST/PUT/DELETE /transactions` - Transaction management
- `GET/POST/PUT/DELETE /budgets` - Budget management
- `GET/POST/PUT/DELETE /goals` - Savings goal management
- `GET/POST/PUT/DELETE /loans` - Loan management
- `GET /users/me` - Current user profile

### Reports & Analytics
- `GET /reports/summary` - Financial summary
- `GET /reports/budgets` - Budget progress
- `GET /reports/goals` - Goals progress
- `GET /reports/loans` - Loans summary
- `GET /reports/insights` - AI-powered insights
- `GET /reports/export` - Export reports (PDF/Excel)

### AI Features
- `POST /ai/categorize` - Auto-categorize transactions
- `POST /ai/chat` - AI chatbot
- `GET /ai/predict-cashflow` - Cashflow prediction
- `GET /ai/insights` - Personalized financial insights

## 📱 Mobile App Screens

- **Authentication** - Login and registration
- **Dashboard** - Financial overview with balance and key metrics
- **Transactions** - Income/expense tracking with add/edit functionality
- **Budgets** - Budget management by category
- **Goals** - Savings goal tracking
- **Loans** - Debt and receivable management
- **Reports** - Financial analytics and export options
- **AI Assistant** - Chatbot and financial advice
- **Profile** - User settings and account management

## 🤖 AI Features Implementation

### Auto-categorization
Automatically categorizes transactions based on description using:
1. Rule-based categorization for common transaction types with 15+ financial categories
2. OpenAI GPT-3.5 integration for sophisticated categorization with confidence scoring

### Cashflow Prediction
Predicts future cashflow using historical data analysis:
1. Multi-period trend analysis (week, month, year)
2. Average income/expense calculation
3. Confidence scoring for predictions
4. Visual data representation with charts

### AI Chatbot
Natural language financial assistant:
1. Financial advice and recommendations in Indonesian language
2. Budgeting and saving tips
3. Personalized responses based on user context
4. Automated financial tips generation

### Smart Insights
Personalized financial recommendations:
1. Spending pattern analysis over time periods
2. Budget adherence monitoring
3. Savings optimization suggestions
4. Category-based spending insights

### Smart Notifications (Foundation Implemented)
Automated alerts for financial events:
1. Budget limit warnings
2. Financial milestone notifications
3. Cashflow prediction alerts
4. Savings goal progress updates

## 🔒 Security

- Encrypted local database (SQLite with SQLCipher)
- JWT-based authentication with secure token storage
- TLS/SSL for all API communications
- Role-based access control (Admin/Member)

## 📦 Dependencies

### Backend
- **Framework**: FastAPI
- **Database**: SQLAlchemy with PostgreSQL/SQLite
- **Authentication**: JWT with OAuth2
- **AI/ML**: OpenAI API
- **Deployment**: Docker-ready

### Mobile App
- **Framework**: Flutter 3.x
- **State Management**: Provider
- **Database**: sqflite with SQLCipher
- **Networking**: http
- **UI**: Material Design 3
- **Charts**: fl_chart

## 🚧 Pending Enhancements

- PDF/Excel export functionality
- Push notification system
- Receipt image processing
- Advanced data visualization
- Multi-currency support

## 📄 License

This project is for educational purposes as part of the KP (Kerja Praktek) program.