@echo off
setlocal
set "PROJECT_ROOT=%~dp0"

echo Starting Review Insight Dashboard...

powershell -NoProfile -Command "if (Get-NetTCPConnection -State Listen -LocalPort 3306 -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
if errorlevel 1 (
  echo MySQL is not running on port 3306. Start the MySQL80 service, then double-click this file again.
  pause
  exit /b 1
)

powershell -NoProfile -Command "if (Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
if errorlevel 1 (
  start "Review Dashboard API" cmd /k "cd /d ""%PROJECT_ROOT%backend"" && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
) else (
  echo Backend is already running on port 8000.
)

powershell -NoProfile -Command "if (Get-NetTCPConnection -State Listen -LocalPort 5173 -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
if errorlevel 1 (
  start "Review Dashboard Web" cmd /k "cd /d ""%PROJECT_ROOT%frontend"" && npm run dev"
) else (
  echo Frontend is already running on port 5173.
)

powershell -NoProfile -Command "Start-Sleep -Seconds 4"
start "" http://127.0.0.1:5173
endlocal
