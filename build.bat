@echo off
rem Builds "release\Text Cleaner 2.0.exe". Needs Python 3.13 to 3.15 from python.org.
cd /d "%~dp0"
py -3 -m venv .venv || goto :failed
.venv\Scripts\python -m pip install -r requirements.txt || goto :failed
.venv\Scripts\python -m unittest || goto :failed
.venv\Scripts\python -m PyInstaller --noconfirm --onefile --windowed --name "Text Cleaner 2.0" --distpath release --add-data "index.html;." main.py || goto :failed
echo.
echo Done. The app is release\Text Cleaner 2.0.exe
pause
exit /b 0

:failed
echo.
echo The build stopped. The error is shown above.
pause
exit /b 1
