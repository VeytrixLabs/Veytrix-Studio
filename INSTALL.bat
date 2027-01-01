@echo off
cd /d "%~dp0"
py -3 setup.py
if errorlevel 1 goto fail
echo Open this folder in Antigravity.
pause
exit /b 0
:fail
echo Check Python, Git and network access. See README.md.
pause
exit /b 1
