@echo off
setlocal EnableExtensions
chcp 65001 >nul
title SQL Optimizer - Start

set "ROOT=%~dp0"
set "LOGD=%ROOT%logs"
mkdir "%LOGD%" 2>nul

echo ============================================
echo   SQL 优化 Agent - Backend
echo ============================================
echo.
echo [LOG] Backend - console window + file:
echo       %LOGD%\backend.log
echo       %LOGD%\backend-install.log
echo ============================================
echo.

set "PYCMD="
py --version >nul 2>&1 && set "PYCMD=py"
if not defined PYCMD python --version >nul 2>&1 && set "PYCMD=python"
if not defined PYCMD (
    echo [ERROR] No python or py. Use real Python or py launcher, not WindowsApps stub.
    echo         Settings - Apps - App execution aliases: turn off python.exe store redirect.
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python command: %PYCMD%
%PYCMD% --version
echo.

if not exist "%ROOT%backend\app.py" (
    echo [ERROR] Missing backend\app.py
    pause
    exit /b 1
)
if not exist "%ROOT%backend\requirements.txt" (
    echo [ERROR] Missing backend\requirements.txt
    pause
    exit /b 1
)

set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"

start "SQL-Optimizer-Backend" "%PS%" -NoExit -NoProfile -ExecutionPolicy Bypass -Command ^
  "$env:SQL_PY='%PYCMD%'; Set-Location '%ROOT%backend'; if (-not (Test-Path 'venv')) { Write-Host ('[{0}] [BACKEND] create venv' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')) -ForegroundColor Cyan; & $env:SQL_PY -m venv venv; if ($LASTEXITCODE -ne 0) { pause; exit $LASTEXITCODE } }; . .\venv\Scripts\Activate.ps1; Write-Host ('[{0}] [BACKEND] pip install' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')) -ForegroundColor Cyan; python -m pip install -r requirements.txt -q *>&1 | Tee-Object -FilePath '%LOGD%\backend-install.log' -Append; if ($LASTEXITCODE -ne 0) { pause; exit $LASTEXITCODE }; Write-Host ('[{0}] [BACKEND] python app.py' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')) -ForegroundColor Cyan; python app.py *>&1 | Tee-Object -FilePath '%LOGD%\backend.log' -Append"

echo [OK] Started window: SQL-Optimizer-Backend
echo     API: http://localhost:8000
echo.
echo Log directory: %LOGD%\
echo This window can be closed.
pause
endlocal
