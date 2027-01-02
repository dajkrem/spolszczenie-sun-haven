@echo off
chcp 65001 >nul
title Spolszczenie Sun Haven
set "PLIKI=%~dp0pliki"
if not exist "%PLIKI%\python\python.exe" (
  echo Najpierw rozpakuj cale archiwum ZIP: prawy przycisk myszy, "Wyodrebnij wszystkie".
  echo Potem uruchom ten plik z rozpakowanego folderu.
  echo.
  pause
  exit /b 1
)
"%PLIKI%\python\python.exe" -E -s -X utf8 "%PLIKI%\narzedzia\wydanie\instalator.py" @POLECENIE@ %*
set "WYNIK=%ERRORLEVEL%"
echo.
pause
exit /b %WYNIK%
