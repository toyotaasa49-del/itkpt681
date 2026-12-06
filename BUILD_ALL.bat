@echo off
rem Double-click: rebuild EVERYTHING, commit + push, build the 6-item submission folder, copy it to D:\
rem Options:  BUILD_ALL.bat --with-password   (put judge password in item 2)
rem           BUILD_ALL.bat --no-push         (offline)
rem           BUILD_ALL.bat --dest E:\        (another drive / USB)
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python src\build_all.py %*
if errorlevel 1 (
  echo.
  echo Stopped. Fix the message above, then run BUILD_ALL.bat again.
  pause
  exit /b 1
)
echo.
echo Done. Everything is ready - see the folder that just opened.
pause
