@echo off
chcp 65001 >nul
setlocal
set PYTHONUTF8=1
py -3 -B "%~dp0manage.py" menu
pause
