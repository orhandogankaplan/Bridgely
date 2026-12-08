@echo off
chcp 65001 >nul
title Bridgely kurulumu
cd /d "%~dp0"
echo.
echo   Bridgely kuruluyor...
echo.

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY goto nopython

if not exist ".venv\Scripts\python.exe" (
  echo   [1/3] Sanal ortam hazirlaniyor...
  %PY% -m venv .venv || goto fail
)
echo   [2/3] Gerekli paketler indiriliyor (ilk seferde 1-2 dakika surer)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt || goto fail
".venv\Scripts\python.exe" -c "import PySide6, segno, psutil" || goto fail
echo   Ses mikseri ve "su an calan" icin ek paketler (olmazsa da calisir)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements-windows.txt || echo   Ek paketler kurulamadi; Bridgely bunlar olmadan da calisir.

echo   [3/3] Kisayollar olusturuluyor...
".venv\Scripts\python.exe" Bridgely.pyw --install || goto fail

powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match 'Bridgely' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" >nul 2>nul
start "" ".venv\Scripts\pythonw.exe" "%~dp0Bridgely.pyw"
echo.
echo   Tamam! Bridgely calisiyor.
echo   - Ekrandaki QR kodunu telefonunun kamerasiyla okut
echo   - Windows guvenlik duvari sorarsa "Erisime izin ver" de
echo   - Baslat menusunde ve masaustunde "Bridgely" kisayolu var
echo.
pause
exit /b 0

:nopython
echo   Python bulunamadi. Acilan sayfadan Python'u indir,
echo   kurarken "Add python.exe to PATH" kutusunu isaretle,
echo   sonra bu dosyayi tekrar calistir.
start https://www.python.org/downloads/
pause
exit /b 1

:fail
echo.
echo   Kurulum yarida kaldi. Bu pencerenin ekran goruntusunu al.
pause
exit /b 1
