@echo off
rem Starts or continues the W1 run, or the W1 rerun with the argument "rerun", and does nothing once it has finished.
rem Safe to start at any time and any number of times: the script refuses a second copy and carries on from the saved
rem records. See w1-run-handoff.md and w1-rerun-handoff.md.
cd /d "%~dp0.."
if not exist outputs mkdir outputs
set SCRIPT=run_w1
set NAME=w1-run
if "%~1"=="rerun" set SCRIPT=run_w1_rerun
if "%~1"=="rerun" set NAME=w1-rerun
findstr /b /c:"W1 run finished" outputs\%NAME%.log >nul 2>&1 && exit /b 0
set PY=python
if exist .venv\Scripts\python.exe set PY=.venv\Scripts\python.exe
%PY% -u scripts\%SCRIPT%.py --config configs\%NAME%.toml --root . >> outputs\%NAME%.log 2>&1
