@echo off
rem Starts or continues the W1 run and does nothing once it has finished. Safe to start at any time and any number of
rem times: run_w1.py refuses a second copy and carries on from the saved records. See w1-run-handoff.md.
cd /d "%~dp0.."
if not exist outputs mkdir outputs
findstr /b /c:"W1 run finished" outputs\w1-run.log >nul 2>&1 && exit /b 0
set PY=python
if exist .venv\Scripts\python.exe set PY=.venv\Scripts\python.exe
%PY% -u scripts\run_w1.py --config configs\w1-run.toml --root . >> outputs\w1-run.log 2>&1
