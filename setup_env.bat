@echo off
echo =================================
echo   Right Now Finance - Setup
echo =================================
echo.

cd Right_Now_back

if not exist .env (
    echo Creating .env file...
    echo # Django Settings > .env
    echo SECRET_KEY=django-insecure-rta7+$3d8jue2#tj@oib9+l@w_#b0wisyy82dv0@ggmcsn@azl >> .env
    echo DEBUG=True >> .env
    echo. >> .env
    echo # API Keys ^(실제 키로 교체하세요^) >> .env
    echo API_KEY=your-api-key-here >> .env
    echo GOOGLE_CLIENT_ID=your-google-client-id >> .env
    echo GOOGLE_CLIENT_SECRET=your-google-client-secret >> .env
    echo. >> .env
    echo # OpenAI API Key for AI recommendations >> .env
    echo OPENAI_API_KEY=your-openai-api-key-here >> .env
    echo. >> .env
    echo # 금융위원회 주식시세정보 API Key >> .env
    echo FSC_STOCK_QUOTE_API_KEY=your-fsc-api-key-here >> .env
    
    echo .env file created successfully!
    echo.
    echo IMPORTANT: 
    echo 1. Edit .env file and replace API keys with your actual keys
    echo 2. Get 금융위원회 API key from: https://www.data.go.kr/data/15094808/openapi.do
    echo 3. Get OpenAI API key from: https://platform.openai.com/
    echo.
) else (
    echo .env file already exists.
)

echo Setup complete! You can now run:
echo - start_backend.bat (to start Django)
echo - start_frontend.bat (to start Vue)
echo.

pause 