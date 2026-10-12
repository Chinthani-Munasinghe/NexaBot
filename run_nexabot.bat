@echo off
title NexaBot - Offline Python Assistant
set "PATH=C:\Users\User\AppData\Local\Programs\Python\Python312;C:\Users\User\AppData\Local\Programs\Python\Python312\Scripts;%PATH%"
python main.py
if errorlevel 1 (
    echo.
    echo An error occurred while launching NexaBot.
    pause
)
