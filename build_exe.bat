@echo off
REM Build script for Circuit Breaker Sticker Generator
REM Creates a standalone Windows EXE

echo Installing dependencies in virtual environment...
if exist venv ( 
    call venv\Scripts\Activate.bat
) else (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\Activate.bat
)

pip install --upgrade pip
pip install reportlab pyinstaller

echo.
echo Building executable...
REM some pyinstaller versions do not support --buildpath, avoid it for compatibility
pyinstaller ^
 --onefile ^
 --clean ^
 --name sticker-generator ^
 --distpath dist ^
 --specpath build_spec ^
 main.py

echo.
echo Build complete!
echo Executable: dist\sticker-generator.exe
echo.
echo You can now run: dist\sticker-generator.exe labels.txt
pause
