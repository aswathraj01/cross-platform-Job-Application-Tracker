# 🚀 Cross-Platform Job Application Tracker

> Track applications, organize your job search, and turn job descriptions into structured records.

![Flutter](https://img.shields.io/badge/Frontend-Flutter-02569B?logo=flutter)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)
![Firestore](https://img.shields.io/badge/Database-Firestore-FFCA28?logo=firebase)
![Chrome](https://img.shields.io/badge/Extension-Manifest_V3-4285F4?logo=googlechrome)

## ✨ What it does

- Track applications across the five stages: Not Applied, Applied, Interview, Rejected, and Offer.
- Enter company, role, location, date, posting link, notes and required skills.
- Extract structured details from descriptions and review them before saving.
- View application statistics and get AI-assisted career guidance.
- Use the Flutter web or Android client; capture details with the Chrome extension.

## 🏗️ Architecture

| Component | Responsibility |
| --- | --- |
| Flutter + Provider | Authentication, dashboard, job management and AI chat |
| FastAPI | Authenticated JSON API, job CRUD and AI endpoints |
| Firebase Auth and Firestore | Identity and user-scoped application records |
| LLM provider | Extraction, career chat and advice (configured by environment) |
| Chrome extension | Capture job details from a browser page |

```text
Flutter client / Chrome extension
                |
           FastAPI API
           /         \
  Firebase Auth     LLM provider
  + Firestore
```

## 📂 Repository layout

```text
backend/
  app/
    models/           Request and response schemas
    routers/          Auth, jobs, AI and extension endpoints
    services/         Firebase, AI and scraping logic
    middleware/       Bearer-token verification
  .env.example        Environment template
  requirements.txt
  Dockerfile
frontend/
  lib/                Flutter models, providers, screens and services
  test/               Flutter tests
chrome-extension/     Manifest V3 extension
render.yaml           Backend deployment configuration
firebase.json         Web hosting configuration
```

## 🚀 Local development

### 1. Start the API

Use Python 3.11 (the backend Dockerfile uses that version).

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cp .env.example .env
# Windows PowerShell: Copy-Item .env.example .env
```

Use a separate Firebase project for development. Enable email/password authentication and Firestore. Set the Firebase API key and service-account path in your own .env; keep the downloaded service-account JSON outside Git. Set the LLM provider, model and corresponding credential in .env if you plan to test AI features; verify the provider's available models and usage costs first.

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [local API docs](http://127.0.0.1:8000/docs). The root health check tests API startup only; it does not prove Firebase or AI connectivity.

### 2. Run the Flutter client

Use a Flutter SDK compatible with the Dart constraint in frontend/pubspec.yaml (Dart ^3.8.1). Change ApiConfig.baseUrl in frontend/lib/config/api_config.dart to http://127.0.0.1:8000/api for local browser development.

```bash
cd frontend
flutter pub get
flutter run -d chrome
```

For Android, use an accessible development API address (the emulator's host mapping or a trusted local network); do not point tests at production.

### 3. Load the Chrome extension

Open chrome://extensions, enable Developer mode, choose **Load unpacked**, and select chrome-extension/. Set the API address in extension settings. Use a dedicated test account and synthetic job content.

## 📡 API overview

All protected job, AI, and extension operations require a Firebase ID token in the Authorization: Bearer header.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | / | API health |
| POST | /api/auth/signup | Register |
| POST | /api/auth/login | Authenticate |
| POST | /api/auth/refresh | Renew token |
| GET, POST | /api/jobs | List or create |
| GET, PUT, DELETE | /api/jobs/{id} | Read, update or delete |
| POST | /api/ai/extract | Extract job data |
| POST | /api/ai/chat | Career chat |
| POST | /api/ai/analyze | Application analysis |
| POST | /api/ai/advice | Job-specific advice |
| POST | /api/extension/scrape | Extract browser content |
| POST | /api/extension/check | Check existing entries |
| POST | /api/extension/capture | Capture an application |

### Partial updates

For PUT /api/jobs/{id}, omit fields to leave them unchanged. Send explicit JSON null to clear a nullable field such as notes, location, or applied date. Null is ignored for required company, role, status and skills fields to preserve the existing record. Send an empty skills array to clear skills.

## 🧪 Testing

From backend/, in the virtual environment:

```bash
python -m unittest app.services.test_job_updates -v
```

The synthetic API regression tests use a mocked Firestore client; no real account, Firebase writes or LLM calls are required. They cover clearing optional fields, preserving omitted and required fields, empty values, and a missing job.

For the frontend:

```bash
cd frontend
flutter analyze
flutter test
```

Test live authentication, actual Firestore behavior, AI responses and real devices separately in a dedicated non-production environment.

## 🔐 Privacy and deployment

- Keep environment files and service-account credentials out of Git. Never reuse shared demo passwords.
- Use synthetic job entries and a separate development account.
- Avoid submitting personal application contents to an AI provider unless you intend to share that information.
- The repository includes Firebase Hosting and Render configuration. Review changes in a separate branch before merging because main may trigger backend deployment.

## 🤝 Contributing

Use a separate feature branch, write focused tests, then open a pull request with the change and its test results.
