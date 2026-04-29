@echo off
echo Installing dependencies...
python -m pip install -q fastapi uvicorn requests bcrypt

echo Starting FastAPI Backend...
start cmd /k "cd backend && python -m uvicorn main:app --reload"

echo Waiting for backend to start...
timeout /t 3 /nobreak > nul

echo Running Scanner...
python scanner.py

echo.
echo Application started! 
echo Open your browser to: http://localhost:8000/
pause
