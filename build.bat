@echo off
chcp 65001 >nul
title Bridgely build
cd /d "%~dp0"
echo.
echo   Building Bridgely.exe ...
if not exist ".venv\Scripts\python.exe" ( py -3 -m venv .venv || goto fail )
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt pyinstaller || goto fail
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements-windows.txt
".venv\Scripts\python.exe" Bridgely.pyw --write-icon build\Bridgely.ico || goto fail
".venv\Scripts\pyinstaller.exe" --noconfirm --clean --windowed --onedir --name Bridgely ^
  --icon build\Bridgely.ico --add-data "bridgely\web;bridgely\web" --collect-submodules winrt --hidden-import pycaw.pycaw Bridgely.pyw || goto fail
echo.
echo   Done: dist\Bridgely\Bridgely.exe
where iscc >nul 2>nul
if %errorlevel%==0 (
  iscc /Q installer\Bridgely.iss && echo   Installer: dist\Bridgely-Setup.exe
) else if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
  "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" /Q installer\Bridgely.iss && echo   Installer: dist\Bridgely-Setup.exe
) else (
  echo   For a one-click Bridgely-Setup.exe, install Inno Setup 6 ^(free, jrsoftware.org^) and run this again.
)
echo.
pause
exit /b 0
:fail
echo.
echo   Build failed. Take a screenshot of this window.
pause
exit /b 1
