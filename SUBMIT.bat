@echo off
rem Double-click: build the submission folder (6 items) + live checklist, then open both.
rem Add password to item 2:  SUBMIT.bat --with-password
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo === 1/2 Build submission folder ===
python src\build_package.py %*
if errorlevel 1 (
  echo.
  echo Stopped. Fix the message above, then run SUBMIT.bat again.
  pause
  exit /b 1
)
echo.
echo === 2/2 Check everything ===
python src\build_submit_list.py
start "" "dist\itkpt681_submission"
start "" "SUBMIT_NOW.html"
echo.
echo Done. Send the folder dist\itkpt681_submission (or dist\itkpt681_submission.zip).
pause
