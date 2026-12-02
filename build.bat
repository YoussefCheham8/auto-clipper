@echo off
setlocal
cd /d "%~dp0"

rem Pick a Python that can actually run the pywebview/.NET stack.
rem Prefer versions where pythonnet (clr) imports cleanly.
set "PY="
py -3.15 -c "import clr" >nul 2>&1 && set "PY=py -3.15"
if not defined PY (
  py -3.12 -c "import clr" >nul 2>&1 && set "PY=py -3.12"
)
if not defined PY (
  py -3 -c "import clr" >nul 2>&1 && set "PY=py -3"
)
if not defined PY (
  python -c "import clr" >nul 2>&1 && set "PY=python"
)
rem No environment has pythonnet yet; fall back to any interpreter and let pip install it.
if not defined PY (
  py -3.15 -c "import sys" >nul 2>&1 && set "PY=py -3.15"
)
if not defined PY (
  py -3.12 -c "import sys" >nul 2>&1 && set "PY=py -3.12"
)
if not defined PY (
  py -3 -c "import sys" >nul 2>&1 && set "PY=py -3"
)
if not defined PY (
  python -c "import sys" >nul 2>&1 && set "PY=python"
)
if not defined PY goto :nopy

echo Using: %PY%
echo [1/2] Installing dependencies...
%PY% -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :fail

echo [2/2] Building Auto-Clipper.exe...
%PY% -m PyInstaller --noconfirm --clean Auto-Clipper.spec
if errorlevel 1 goto :fail

echo.
echo Done: %~dp0dist\Auto-Clipper.exe
exit /b 0

:nopy
echo.
echo No working Python found. Install Python 3.11+ or the "py" launcher.
exit /b 1

:fail
echo.
echo Build failed.
exit /b 1
