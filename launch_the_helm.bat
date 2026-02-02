@echo off
echo Starting The Helm (Headless Mode)...

:: 1. Start Backend
echo Launching Backend (FastAPI)...
start "The Helm - Backend" cmd /k "cd /d C:\Users\mike1\Documents\The Helm\agency-os-backend && .\.venv\Scripts\activate && uvicorn app.main:app --reload"

:: 2. Start Ngrok
echo Launching Ngrok Tunnel (Port 8000)...
start "The Helm - Ngrok" cmd /k "ngrok http 8000"

echo All headless components launched!
pause
