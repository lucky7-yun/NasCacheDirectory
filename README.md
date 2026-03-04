# Project Overview and Local Startup

## Key Features
- RBAC permission control (super admin and normal users)
- Approval flow, operation logs, user/role/menu management
- Project import/export (visible and available only to super admins)
- Frontend import progress bar, detailed error download, and permission hints

This is a sample FastAPI + Vue 3 (Vite) repository with approvals, operation logs, and import/export features.

## Quick Start (Windows)

Root-level helper scripts:
- start_all.bat: start frontend and backend together
- stop_services.bat: stop frontend/backend windows
- init_database.bat: initialize database and menu data
- STARTUP_GUIDE.md: full startup instructions

1. Backend

```powershell
cd d:\NasCacheDirectory\backend
# activate virtual environment if already created
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

2. Frontend

```powershell
cd d:\NasCacheDirectory\frontend
npm install
npm run dev
```


## Import/Export and Permissions

- Only super admins can see and use import/export buttons.
- Import supports progress display and failed rows are exported as import_errors.json.
- Backend import/export endpoints enforce permission checks and return 403 for non-super-admin users.

## Tests and Scripts

scripts/ includes:
  - test_approvals.py: approval creation and approval actions
  - test_approval_comments.py: approval comments
  - create_project_and_check_logs.py: project and logs checks
  - api_tests.py: end-to-end smoke tests

Run end-to-end tests:
```powershell
cd d:\NasCacheDirectory
D:/NasCacheDirectory/.venv/Scripts/python.exe scripts/api_tests.py
```

## Unit/API/E2E Testing

backend/tests contains RBAC-related automated tests (pytest).
Playwright or Vitest is recommended for frontend E2E testing.

## Contribution and PR Flow

1. Create a branch (e.g. feature/xxx)
2. Commit code (with tests)
3. Push to remote
4. Open a Pull Request on GitHub with change summary
5. Merge after CI and review pass

Developer Notes

- Do not commit frontend/node_modules (already ignored in .gitignore).
- Create a branch and commit changes before pushing to remote.
