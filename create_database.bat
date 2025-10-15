@echo off
echo.
echo ================================================================
echo  Flask Email Monitor - Database Creation Helper
echo ================================================================
echo.

:: Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Running as Administrator
) else (
    echo ⚠️  Not running as Administrator - some operations may fail
)

echo.
echo Choose a method to create the database:
echo.
echo 1. PowerShell method (requires Access/Access Runtime)
echo 2. Manual instructions
echo 3. Exit
echo.

set /p choice="Enter choice (1-3): "

if "%choice%"=="1" (
    echo.
    echo 🔧 Running PowerShell script...
    powershell -ExecutionPolicy Bypass -File "create_empty_accdb.ps1"
    goto end
)

if "%choice%"=="2" (
    echo.
    echo 📖 Manual Database Creation Instructions:
    echo.
    echo Method A - Using Microsoft Access:
    echo 1. Open Microsoft Access
    echo 2. Click "Blank database"
    echo 3. Save as: C:\email_monitor\email_monitor.accdb
    echo 4. Close Access (don't add tables)
    echo.
    echo Method B - Alternative path:
    echo 1. Create folder: %%USERPROFILE%%\Documents\email_monitor\
    echo 2. Create empty .accdb file there
    echo 3. Update config.py with new path
    echo.
    echo After creating the .accdb file:
    echo 1. Run: python setup_database.py
    echo 2. Run: python app.py
    echo.
    goto end
)

if "%choice%"=="3" (
    goto end
)

echo Invalid choice. Please try again.
goto start

:end
echo.
pause