@echo off
TITLE Mastering App - HYPER DEBUG
SETLOCAL EnableDelayedExpansion

:: 1. SET PROJECT FOLDER
SET "PROJECT_DIR=D:\NewProjectCode"

echo ========================================
echo        DIAGNOSTIC BOOT SEQUENCE
echo ========================================
echo TIME: %TIME%
echo RUNNING FROM: %~dp0
echo TARGET PATH: %PROJECT_DIR%
echo.

:: 2. JUMP TO DRIVE
D:
if %ERRORLEVEL% neq 0 (
    echo [CRITICAL ERROR] COULD NOT ACCESS D: DRIVE
    pause
    exit /b
)

:: 3. JUMP TO FOLDER
cd /d "%PROJECT_DIR%"
if %ERRORLEVEL% neq 0 (
    echo [CRITICAL ERROR] COULD NOT ACCESS FOLDER: %PROJECT_DIR%
    pause
    exit /b
)
echo [STATUS] CD SUCCESSFUL. CURRENT DIR: %CD%

:: 4. CHECK FOR VIRTUAL ENV OR USE SYSTEM PYTHON
if exist "venv\Scripts\python.exe" (
    echo [STATUS] USING VIRTUAL ENVIRONMENT
    SET "PYTHON=venv\Scripts\python.exe"
) else (
    echo [WARNING] NO VENV FOUND, TRYING SYSTEM PYTHON
    where python >nul 2>nul
    if %ERRORLEVEL% equ 0 (
        SET "PYTHON=py"
    ) else (
        echo [CRITICAL ERROR] NO PYTHON INSTALLATION FOUND
        echo Please install Python from https://python.org
        pause
        exit /b
    )
)
echo [STATUS] PYTHON: %PYTHON%

:: 5. INSTALL DEPENDENCIES IF NEEDED
%PYTHON% -m pip install -q -r requirements.txt 2>nul

:: 6. LAUNCH WITH LOGGING
echo.
echo [STATUS] EXECUTING MAIN.PY...
echo ----------------------------------------
%PYTHON% main.py
echo ----------------------------------------
echo [STATUS] CODE EXITED WITH: %ERRORLEVEL%

echo.
echo THE WINDOW WILL NOT CLOSE UNTIL YOU PRESS A KEY.
pause
    exit /b
)

:: 3. JUMP TO FOLDER
cd /d "%PROJECT_DIR%"
if %ERRORLEVEL% neq 0 (
    echo [CRITICAL ERROR] COULD NOT ACCESS FOLDER: %PROJECT_DIR%
    pause
    exit /b
)
echo [STATUS] CD SUCCESSFUL. CURRENT DIR: %CD%

:: 4. CHECK PYTHON
if not exist "venv\Scripts\python.exe" (
    echo [CRITICAL ERROR] PYTHON NOT FOUND AT: %CD%\venv\Scripts\python.exe
    dir /s venv
    pause
    exit /b
)
echo [STATUS] PYTHON BINARY VERIFIED.

:: 5. LAUNCH WITH LOGGING
echo.
echo [STATUS] EXECUTING MAIN.PY...
echo ----------------------------------------
"venv\Scripts\python.exe" main.py
echo ----------------------------------------
echo [STATUS] CODE EXITED WITH: %ERRORLEVEL%

echo.
echo THE WINDOW WILL NOT CLOSE UNTIL YOU PRESS A KEY.
pause
