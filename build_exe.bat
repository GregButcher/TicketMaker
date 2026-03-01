@echo off
REM Build script for Circuit Breaker Sticker Generator
REM Creates a standalone Windows EXE

echo Installing dependencies...
pip install reportlab pyinstaller

echo.
echo Building executable...
pyinstaller ^
 --onefile ^
 --clean ^
 --name sticker-generator ^
 --distpath dist ^
 --specpath build_spec ^
 --buildpath build_temp ^
 main.py

echo.
echo Build complete!
echo Executable: dist\sticker-generator.exe
echo.
echo You can now run: dist\sticker-generator.exe labels.txt
pause
