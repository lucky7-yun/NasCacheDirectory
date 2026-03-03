# Startup Guide

## Overview
This project is an RBAC management system with two parts:
- Frontend: Vue 3 + Vite + TypeScript
- Backend: FastAPI + SQLAlchemy + MySQL

## Prerequisites

### Backend
- Python 3.14
- MySQL 5.7+ running on 127.0.0.1:3306
- Database: rbac_admin
- User: root
- Password: 1234

### Frontend
- Node.js and npm

## Start Options

### Option 1: One-click startup (recommended)

Double-click start_all.bat to start frontend and backend together.

To stop services, double-click stop_services.bat.

### Option 2: Start from PowerShell

#### 0) Initialize database (first run only)
Make sure MySQL is running and rbac_admin exists, then run:

```powershell
cd d:\NasCacheDirectory
./init_database.bat
```

Default admin account:
- Username: admin
- Password: admin123

#### 1) Start backend (window 1)
```powershell
cd d:\NasCacheDirectory\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2) Start frontend (new window)
```powershell
cd d:\NasCacheDirectory\frontend
npm install
npm run dev
```

### Option 3: Start from subfolder scripts

1. Run backend\start_backend.bat
2. Run frontend\start_frontend.bat

## URLs
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Database Configuration
Default values are defined in backend/app/core/config.py:
- MYSQL_HOST=127.0.0.1
- MYSQL_PORT=3306
- MYSQL_USER=root
- MYSQL_PASSWORD=1234
- MYSQL_DB=rbac_admin

You can override them with backend/.env:
```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=rbac_admin
```

## Notes
1. Ensure MySQL is running and rbac_admin exists.
2. Backend creates tables automatically.
3. Frontend proxy forwards /api to http://127.0.0.1:8000.
