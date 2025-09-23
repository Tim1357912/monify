# Family Finance Mobile App

A comprehensive family finance management app built with Flutter.

## Prerequisites

Before you can run this app, you need to install:

1. **Flutter SDK** - [Installation Guide](https://flutter.dev/docs/get-started/install)
2. **Android Studio** - For Android development and emulator
3. **Xcode** (macOS only) - For iOS development and simulator

## Setup Instructions

1. **Install Flutter**
   ```bash
   # Download Flutter SDK from https://flutter.dev/docs/get-started/install
   # Extract to a folder (e.g., C:\flutter on Windows)
   # Add Flutter to your PATH environment variable
   ```

2. **Verify Installation**
   ```bash
   flutter doctor
   ```

3. **Install Dependencies**
   ```bash
   cd mobile
   flutter pub get
   ```

4. **Run the App**
   ```bash
   # Connect your device or start an emulator
   flutter run
   ```

## Running on Different Platforms

### Android
1. Connect an Android device with USB debugging enabled
2. Or start an Android emulator from Android Studio
3. Run:
   ```bash
   flutter run
   ```

### iOS (macOS only)
1. Connect an iOS device with development mode enabled
2. Or start an iOS simulator from Xcode
3. Run:
   ```bash
   flutter run
   ```

### Web
To run the app in a web browser:
```bash
flutter run -d chrome
```

## Project Structure

```
lib/
├── main.dart              # App entry point
├── app.dart               # Main app widget
├── models/                # Data models
├── screens/               # UI screens
├── providers/             # State management
├── services/              # API services
├── widgets/               # Custom widgets
└── utils/                 # Utility functions and constants
```

## Features

- User authentication (register/login)
- Transaction management (income/expense tracking)
- Budget planning and monitoring
- Savings goals tracking
- Loan/debt management
- Financial reporting and analytics
- Offline-first architecture with online sync

## Backend API

The mobile app connects to the FastAPI backend running on `http://localhost:8000`.
Make sure the backend is running before using the app.

## Troubleshooting

1. **Flutter not found**: Make sure Flutter is added to your PATH
2. **No connected devices**: Connect a device or start an emulator
3. **Build errors**: Run `flutter clean` and then `flutter pub get`

## Development

To contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request