@echo off
title NexaBot - Offline Python Assistant

:: Add common user python directories to PATH if present
if exist "%LOCALAPPDATA%\Programs\Python\Python312" (
    set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%PATH%"
)
if exist "%LOCALAPPDATA%\Programs\Python\Python311" (
    set "PATH=%LOCALAPPDATA%\Programs\Python\Python311;%LOCALAPPDATA%\Programs\Python\Python311\Scripts;%PATH%"
)
if exist "C:\Python312" (
    set "PATH=C:\Python312;C:\Python312\Scripts;%PATH%"
)

python main.py
if errorlevel 1 (
    where py >nul 2>nul
    if %errorlevel% equ 0 (
        py -3 main.py
        goto :end
    )
    echo.
    echo An error occurred while launching NexaBot.
    echo Please verify Python 3.8+ is installed on this machine.
    pause
)

:end
