@echo off
chcp 65001 >nul
title ASO Keyword Sniper - San Keo Thom Top 1 Google Play
color 0A
cd /d "%~dp0"

echo ========================================================
echo       ASO KEYWORD SNIPER - INDIE DEVELOPER TOOL
echo ========================================================
echo.

:: 1. Kiem tra va giai phong cong 8500 neu bi tien trinh cu chiem giu
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8500 ^| findstr LISTENING') do (
    taskkill /f /pid %%a >nul 2>&1
)
timeout /t 1 /nobreak >nul

echo Dang khoi dong may chu va mo trinh duyet...
python main.py
pause
