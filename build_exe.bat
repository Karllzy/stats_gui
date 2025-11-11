@echo off
REM Build pqstats GUI executable with PyInstaller
REM This script creates a standalone executable for Windows

echo ========================================
echo pqstats GUI - PyInstaller Build Script
echo ========================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [ERROR] PyInstaller is not installed
    echo.
    echo Installing PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [ERROR] Failed to install PyInstaller
        pause
        exit /b 1
    )
)

echo [1/4] Cleaning old build files...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [2/4] Building executable...
echo.
echo Building with spec configuration file...
pyinstaller --clean pqstats_gui.spec

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo [3/4] Checking output files...
if exist dist\pqstats_gui.exe (
    echo [SUCCESS] Generated: dist\pqstats_gui.exe
    
    REM Get file size
    for %%A in (dist\pqstats_gui.exe) do (
        set size=%%~zA
        set /a sizeMB=%%~zA/1024/1024
    )
    echo [INFO] File size: !sizeMB! MB
) else (
    echo [ERROR] Output file not found
    pause
    exit /b 1
)

echo.
echo [4/4] Cleaning temporary files...
if exist build rmdir /s /q build

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Executable location: dist\pqstats_gui.exe
echo.
echo You can now:
echo 1. Run dist\pqstats_gui.exe to test
echo 2. Share dist\pqstats_gui.exe with colleagues
echo 3. First run may take a few seconds to initialize
echo.
echo Notes:
echo - Large file size (100-200MB) is normal
echo - Antivirus may flag it - add to trusted list
echo - No Python installation required to run
echo.
pause

