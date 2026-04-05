@echo off
title Kar Analiz Otomasyonu - Goktug
echo Goktug, sistem baslatiliyor... Lutfen bekleyin.
echo.

:: Projenin bulundugu klasore git
cd /d "%~dp0"

:: Python calistir
python main.py

:: Eger bir hata olursa pencere hemen kapanmasin, hatayi gorelim
if %errorlevel% neq 0 (
    echo.
    echo [HATA] Program durdu! Yukaridaki hata mesajini kontrol et.
    pause
)