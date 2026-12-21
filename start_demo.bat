@echo off
chcp 65001 >nul
setlocal EnableExtensions
title MY_LEGAL_AI - Web Demo

set "ROOT_DIR=%~dp0"
set "APP_DIR=%ROOT_DIR%ollama_data"
set "URL=http://127.0.0.1:8000"

if not exist "%APP_DIR%\web\app.py" (
    echo [LOI] Khong tim thay "%APP_DIR%\web\app.py"
    pause
    exit /b 1
)

cd /d "%APP_DIR%"

rem Chon Python (uu tien .venv neu co)
set "PYTHON_EXE=python"
if exist "%APP_DIR%\.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%APP_DIR%\.venv\Scripts\python.exe"
) else if exist "%ROOT_DIR%.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%ROOT_DIR%.venv\Scripts\python.exe"
)

echo ========================================================
echo   MY_LEGAL_AI - Khoi dong nhanh Web Demo
echo   Python: %PYTHON_EXE%
echo   URL   : %URL%
echo ========================================================
echo.

rem Kiem tra Ollama
curl.exe -sf http://127.0.0.1:11434/api/tags >nul 2>&1
if errorlevel 1 (
    where ollama >nul 2>&1
    if not errorlevel 1 (
        echo [1/3] Dang khoi dong Ollama server...
        start "" /B ollama serve >nul 2>&1
        timeout /t 3 /nobreak >nul
    ) else (
        echo [CANH BAO] Khong tim thay lenh 'ollama'. Ban van co the xem dieu luat, nhung can Ollama de sinh cau tra loi IRAC.
    )
) else (
    echo [1/3] Ollama dang san sang.
)

rem Kiem tra neu server da chay san tren cong 8000
curl.exe -sf %URL%/api/health >nul 2>&1
if not errorlevel 1 (
    echo [2/3] Web Demo da dang chay tai %URL%.
    echo [3/3] Dang mo trinh duyet...
    start "" "%URL%"
    exit /b 0
)

echo [2/3] Dang khoi dong FastAPI server tai %URL%...
echo [3/3] Trinh duyet se tu dong mo khi server san sang.
echo       (Nhan Ctrl+C de dung server)
echo.

rem Cho server san sang roi tu mo trinh duyet (toi da ~20 giay)
start "" /B powershell -NoProfile -WindowStyle Hidden -Command "for ($i = 0; $i -lt 40; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing -Uri '%URL%/api/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { Start-Process '%URL%'; exit 0 } } catch {}; Start-Sleep -Milliseconds 500 }"

"%PYTHON_EXE%" web\app.py
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
    echo.
    echo [LOI] Server dung voi ma loi %EXIT_CODE%.
    pause
)
exit /b %EXIT_CODE%
