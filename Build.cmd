@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
where py.exe >nul 2>nul
if errorlevel 1 goto python
py.exe -3 -B install.py %*
goto done
:python
python.exe -B install.py %*
:done
if errorlevel 1 (
echo Build failed. Read the message above. This kit requires Python 3.9 or later.
pause
exit /b 1
)
exit /b 0
