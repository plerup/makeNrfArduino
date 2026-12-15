@echo off
rem ====================================================================================
rem Starts the installation of makeNrfArduino on Windows, see install.py
rem Python and Git for Windows are installed with winget if they are missing
rem Can also be downloaded and run without the rest of the repository
rem
rem Options:
rem   --use_defaults     No prompts, default values are used
rem   --root=DIR         Installation root directory
rem   --bin_dir=DIR      Directory for the command shortcuts
rem   --bsp=VERSION      Tag or branch of the Adafruit BSP repo
rem
rem This file must have Windows line endings
rem ====================================================================================
setlocal
set "REPO=https://github.com/plerup/makeNrfArduino.git"
set "WINGET_OPTIONS=--exact --source winget --silent --accept-source-agreements --accept-package-agreements"

call :find_git
if not errorlevel 1 goto git_ok
echo Installing Git for Windows, admin rights are required for this...
call :winget Git.Git
call :find_git
if not errorlevel 1 goto git_ok
echo * Error: Failed to install Git. Install it from https://git-scm.com and try again
exit /b 1
:git_ok

call :find_python
if not errorlevel 1 goto python_ok
echo Installing Python...
call :winget Python.Python.3.13
call :find_python
if not errorlevel 1 goto python_ok
echo * Error: Failed to install Python. Install it from https://python.org and try again
exit /b 1
:python_ok

if not exist "%~dp0makeNrfArduino.mk" goto download
if not exist "%~dp0install.py" goto download
%PYTHON_COM% "%~dp0install.py" %*
exit /b %errorlevel%

:download
rem Not started from a cloned repo
set "TMP_REPO=%TEMP%\makeNrfArduino_%RANDOM%%RANDOM%"
echo Downloading makeNrfArduino from GitHub...
git clone -q "%REPO%" "%TMP_REPO%"
if errorlevel 1 exit /b 1
%PYTHON_COM% "%TMP_REPO%\install.py" --downloaded %*
set "RESULT=%errorlevel%"
rmdir /s /q "%TMP_REPO%"
exit /b %RESULT%

rem ------------------------------------------------------------------------------------
:winget
where winget >nul 2>nul
if errorlevel 1 echo * winget was not found
if errorlevel 1 exit /b 1
winget install --id %1 %WINGET_OPTIONS%
exit /b

rem ------------------------------------------------------------------------------------
rem The path of this command window is not updated by an installation, so the default
rem directories are also checked
:find_git
where git >nul 2>nul
if not errorlevel 1 exit /b 0
if exist "%ProgramFiles%\Git\cmd\git.exe" goto git_system
if exist "%LocalAppData%\Programs\Git\cmd\git.exe" goto git_user
exit /b 1
:git_system
set "PATH=%PATH%;%ProgramFiles%\Git\cmd"
exit /b 0
:git_user
set "PATH=%PATH%;%LocalAppData%\Programs\Git\cmd"
exit /b 0

rem ------------------------------------------------------------------------------------
rem Python is started as a test, as the command can be just a link to the Microsoft Store
:find_python
set "PYTHON_TEST=import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 8))"
set "PYTHON_COM=py -3"
%PYTHON_COM% -c "%PYTHON_TEST%" >nul 2>nul
if not errorlevel 1 exit /b 0
set "PYTHON_COM=python"
%PYTHON_COM% -c "%PYTHON_TEST%" >nul 2>nul
if not errorlevel 1 exit /b 0
set "PYTHON_COM="
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do if exist "%%~D\python.exe" set PYTHON_COM="%%~D\python.exe"
if not defined PYTHON_COM exit /b 1
%PYTHON_COM% -c "%PYTHON_TEST%" >nul 2>nul
if not errorlevel 1 exit /b 0
exit /b 1
