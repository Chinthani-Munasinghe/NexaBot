@echo off
title NexaBot - CLI Terminal Mode
set "PATH=C:\Users\User\AppData\Local\Programs\Python\Python312;C:\Users\User\AppData\Local\Programs\Python\Python312\Scripts;%PATH%"
python main.py --cli
if errorlevel 1 (
    echo.
    echo An error occurred while running NexaBot CLI.
    pause
)
