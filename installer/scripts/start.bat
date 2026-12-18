@echo off
chcp 65001 >nul
title ERPNext Arabic Edition - تشغيل
echo ============================================
echo   تشغيل ERPNext Arabic Edition
echo   المطور: taha deab
echo ============================================
echo.
echo [1/2] بدء الخدمات...
"%ProgramFiles%\Docker\Docker Desktop.exe" >nul 2>&1
timeout /t 15 /nobreak >nul
cd /d "%~dp0..\docker"
docker compose up -d
echo.
echo [2/2] فتح الواجهة في المتصفح بعد تهيئة الموقع...
timeout /t 20 /nobreak >nul
start "" http://localhost:8080
echo.
echo تم! افتح http://localhost:8080 في المتصفح
echo المستخدم: Administrator    كلمة المرور: admin
echo.
pause
