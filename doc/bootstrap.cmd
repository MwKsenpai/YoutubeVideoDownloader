@echo off
setlocal
pushd "%~dp0.." || exit /b 1
set "PY="
for %%P in (py.exe python.exe) do (
    %%P -c "import sys,tkinter,venv;sys.exit(sys.version_info < (3,11) or sys.maxsize < 2**32)" >nul 2>&1
    if not errorlevel 1 (
        set "PY=%%P"
        goto run
    )
)
echo Python telepitese...
winget install --id Python.Python.3.13 --exact --source winget --scope user --silent --accept-source-agreements --accept-package-agreements
set "PY=%LocalAppData%\Programs\Python\Python313\python.exe"
if not exist "%PY%" exit /b 1
:run
"%PY%" YTCD.pyw
exit /b %errorlevel%
