@echo off
echo ============================================================
echo Starting RentWise AI (FastAPI Backend + React Frontend)
echo ============================================================

call venv\Scripts\activate

echo Launching FastAPI Backend on http://127.0.0.1:8000 ...
start "RentWise FastAPI Backend" cmd /k "venv\Scripts\activate && uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"

echo Launching React Frontend on http://localhost:5173 ...
cd frontend
start "RentWise React Frontend" cmd /k "npm run dev"

echo ============================================================
echo RentWise AI is starting!
echo Backend API Docs: http://127.0.0.1:8000/docs
echo React App:       http://localhost:5173
echo ============================================================
