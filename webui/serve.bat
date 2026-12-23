@echo off
chcp 65001 >nul
setlocal
title in4me
set "HERE=%~dp0"
set "PORT=8571"
set "URL=http://localhost:8571/"
cd /d "%HERE%.." || (echo Could not enter build folder.& pause & exit /b 1)
for /f "delims=" %%N in ('where node 2^>nul') do if not defined NODE set "NODE=%%N"
if not defined NODE if exist "%ProgramFiles%\nodejs\node.exe" set "NODE=%ProgramFiles%\nodejs\node.exe"
if not defined NODE if exist "%LOCALAPPDATA%\Programs\nodejs\node.exe" set "NODE=%LOCALAPPDATA%\Programs\nodejs\node.exe"
if not defined NODE if exist "%LOCALAPPDATA%\pi-node\current\node.exe" set "NODE=%LOCALAPPDATA%\pi-node\current\node.exe"
for /d %%D in ("%USERPROFILE%\.local\node-*") do for /d %%V in ("%%~fD\*") do if not defined NODE if exist "%%~fV\node.exe" set "NODE=%%~fV\node.exe"
if not defined NODE (echo Node.js was not found. Install it from https://nodejs.org/ & pause & exit /b 1)
powershell -NoProfile -Command "$t=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,%PORT%); try { $t.Start(); $t.Stop(); exit 0 } catch { exit 1 }"
if errorlevel 1 (echo Port %PORT% is already in use. Close its host window and try again.& pause & exit /b 1)
echo in4me  %URL%
start "in4me host" cmd /k ""%NODE%" "%HERE%server.mjs" --root "out\web" --port %PORT% --hide webui"
powershell -NoProfile -Command "$d=(Get-Date).AddSeconds(20); do { try { $c=[Net.Sockets.TcpClient]::new(); $c.Connect('127.0.0.1',%PORT%); $c.Dispose(); exit 0 } catch { Start-Sleep -Milliseconds 250 } } while ((Get-Date)-lt $d); exit 1"
if errorlevel 1 (echo Host did not start on port %PORT%.& pause & exit /b 1)
echo Press O to open the page.
choice /c OQ /n /m "O = open, Q = quit: "
if errorlevel 2 exit /b 0
if exist "C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" (
  start "" "C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" "http://localhost:8571/"
) else (
  start "" "http://localhost:8571/"
)
endlocal
