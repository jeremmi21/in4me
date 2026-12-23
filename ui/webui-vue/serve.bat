@echo off
chcp 65001 >nul
setlocal
title in4me

rem makeuicute batmode launcher (dev server). Double-click this file.
rem The dev server runs in this window; closing the window stops it.

set "HERE=%~dp0"

rem cd to the project folder, .. above this one
cd /d "%HERE%.."
if errorlevel 1 (
  echo.
  echo   Could not enter the project folder next to this file.
  echo.
  pause
  exit /b 1
)

where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo   Node.js is not on PATH. Install it from https://nodejs.org/
  echo   and run this file again.
  echo.
  pause
  exit /b 1
)

if not exist "package.json" (
  echo.
  echo   No package.json next to this file. This launcher runs an npm script.
  echo.
  pause
  exit /b 1
)

echo.
echo   in4me
echo   starting the dev server, then opening the browser
echo.
echo   stop: close this window
echo.

node "%HERE%devhost.mjs" --root "." --script dev --url "http://localhost:5180/" --browser "C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
if errorlevel 1 (
  echo.
  echo   The dev server stopped.
  echo.
  pause
)
endlocal
