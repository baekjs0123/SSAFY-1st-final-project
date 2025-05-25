@echo off
echo =================================
echo   Right Now Finance - Backend
echo =================================
echo.

cd Right_Now_back

echo Activating virtual environment...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Installing requirements...
    pip install -r requirements.txt
)

echo.
echo Checking migrations...
python manage.py makemigrations
python manage.py migrate

echo.
echo Starting Django server...
echo Server will run at: http://127.0.0.1:8000
echo.
python manage.py runserver

pause 