@echo off
echo =================================
echo   Right Now Finance - Frontend
echo =================================
echo.

cd Right_Now_front

echo Installing dependencies...
if not exist node_modules (
    npm install
)

echo.
echo Starting Vue development server...
echo Frontend will run at: http://127.0.0.1:5173
echo.
npm run dev

pause 