@echo off
title Maktabati
set "SHAMELA_PYTHON=%~dp0python\python.exe"
set "MAKTABATI_APP=1"
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "PYTHONHOME="
set "PYTHONPATH="
set "HF_HUB_DISABLE_SYMLINKS_WARNING=1"
"%SHAMELA_PYTHON%" "%~dp0app\start.py" %*
if errorlevel 1 if not defined CI pause
