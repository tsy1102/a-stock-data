@echo off
REM Compatibility launcher for Drive backfill from cmd.exe. Requires PowerShell 7.
REM Runtime discovery and project temp handling live in the PowerShell launcher.
where.exe pwsh.exe >nul 2>&1
if errorlevel 1 (
    echo [ERROR] PowerShell 7 ^(pwsh.exe^) is required.>&2
    exit /b 1
)
pwsh.exe -NoLogo -NoProfile -File "%~dp0run_with_system_python.ps1" "%~dp0upload_reports_to_gd.py" %*
exit /b %errorlevel%
