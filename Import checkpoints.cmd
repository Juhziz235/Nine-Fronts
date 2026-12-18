@echo off
call "%~dp0Build.cmd" --import-checkpoints %*
if not errorlevel 1 pause
