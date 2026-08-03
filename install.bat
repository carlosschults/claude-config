@echo off
:: Installs custom Claude Code skills to %USERPROFILE%\.claude\skills\.
:: Safe to re-run -- existing skills are overwritten with the latest version.

setlocal enabledelayedexpansion

set "SKILLS_SOURCE=%~dp0skills"
set "SKILLS_DEST=%USERPROFILE%\.claude\skills"

if not exist "%SKILLS_DEST%" (
    mkdir "%SKILLS_DEST%"
    echo Created %SKILLS_DEST%
)

set /a count=0

for /d %%D in ("%SKILLS_SOURCE%\*") do (
    xcopy /E /I /Y "%%D" "%SKILLS_DEST%\%%~nxD\" >nul
    echo Installed: %%~nxD
    set /a count+=1
)

if %count%==0 (
    echo No skill directories found in %SKILLS_SOURCE%
    exit /b 0
)

echo.
echo Done. %count% skill(s) installed to %SKILLS_DEST%
endlocal
