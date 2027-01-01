@echo off
setlocal
cd /d "%~dp0"
py -3 setup.py || goto fail
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || py -3 -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt || goto fail
".venv\Scripts\python.exe" studio.py test || goto fail
echo Veytrix Studio ready. Reopen this folder in Antigravity.
pause
exit /b 0
:fail
echo Setup incomplete. Check the error above and README.md.
pause
exit /b 1
