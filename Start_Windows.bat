@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || goto folder
if not exist "app.py" goto folder
if not exist "requirements.txt" goto folder
if not exist "models\hotel.joblib" goto folder
set "VENV=.venv312"
set "RUN=%VENV%\Scripts\python.exe"
set "CHECK=import sys,struct;sys.exit(0 if sys.version_info[:2]==(3,12) and struct.calcsize('P')==8 else 1)"
if exist "%RUN%" (
  "%RUN%" -c "%CHECK%" >nul 2>&1 && goto packages
)
echo Looking for 64-bit Python 3.12...
set "FOUND="
call :probe "%LocalAppData%\Programs\Python\Python312\python.exe"
call :probe "%ProgramFiles%\Python312\python.exe"
call :probe "%LocalAppData%\Python\pythoncore-3.12-64\python.exe"
call :probe "C:\Python312\python.exe"
for /f "tokens=2,*" %%A in ('reg query "HKCU\Software\Python\PythonCore\3.12\InstallPath" /v ExecutablePath 2^>nul') do call :probe "%%B"
for /f "tokens=2,*" %%A in ('reg query "HKLM\Software\Python\PythonCore\3.12\InstallPath" /v ExecutablePath 2^>nul') do call :probe "%%B"
for /f "delims=" %%F in ('where python3.12.exe python.exe python3.exe 2^>nul') do call :probe "%%F"
if defined FOUND goto create
where py.exe >nul 2>&1 || goto missing
py -3.12 -c "%CHECK%" >nul 2>&1 || goto missing
py -3.12 -m venv "%VENV%" || goto envfail
goto install
:probe
if defined FOUND exit /b 0
if not exist "%~1" exit /b 0
if /i "%~1"=="%LocalAppData%\Microsoft\WindowsApps\python.exe" exit /b 0
if /i "%~1"=="%LocalAppData%\Microsoft\WindowsApps\python3.exe" exit /b 0
"%~1" -c "%CHECK%" >nul 2>&1 && set "FOUND=%~1"
exit /b 0
:create
echo Found "%FOUND%"
"%FOUND%" -m venv "%VENV%" || goto envfail
goto install
:packages
if exist "%VENV%\ready.txt" goto launch
:install
echo Installing the project packages. Keep this window open.
"%RUN%" -m pip install -r requirements.txt || goto pipfail
echo ready>"%VENV%\ready.txt"
:launch
echo Starting StaySure. Press Ctrl+C to stop.
"%RUN%" -m streamlit run app.py --server.address localhost --server.headless false
if errorlevel 1 goto launchfail
exit /b 0
:missing
echo Python 3.12 64-bit was not found. Install it and run this file again.
echo Select Windows installer (64-bit) and check Add python.exe to PATH.
echo https://www.python.org/downloads/release/python-31210/
choice /c YN /m "Open the official Python download page"
if errorlevel 2 goto stop
start "" "https://www.python.org/downloads/release/python-31210/"
goto stop
:folder
echo Extract the whole ZIP first. Keep this file next to app.py and requirements.txt.
goto stop
:envfail
echo Python found but environment setup failed. Use a writable folder and check the error above.
goto stop
:pipfail
echo Package installation failed. Check the connection and the pip error above.
goto stop
:launchfail
echo Streamlit could not start. Check the error above.
:stop
pause
exit /b 1
