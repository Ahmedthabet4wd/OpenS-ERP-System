@echo off
chcp 65001 >nul
title ERPNext Arabic Edition - إيقاف
echo ============================================
echo   إيقاف ERPNext Arabic Edition
echo   المطور: taha deab
echo ============================================
echo.
cd /d "%~dp0..\docker"
docker compose down
echo.
echo تم إيقاف النظام. بياناتك محفوظة ولن تُفقد.
echo لإعادة التشغيل استخدم: start.bat
echo.
pause
