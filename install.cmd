@echo off
rem Starts the installation of makeNrfArduino on Windows, see install.py
rem Requires Python and Git for Windows
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%~dp0install.py" %*
  exit /b
)
rem The python command can be a link to the Microsoft Store, which is not usable
python -c "" >nul 2>nul
if not errorlevel 1 (
  python "%~dp0install.py" %*
  exit /b
)
echo * Error: Python was not found. Install it from https://python.org or with: winget install Python.Python.3.13
exit /b 1
