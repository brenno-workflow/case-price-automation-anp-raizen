@echo off
title ANP - Acompanhamento de Precos

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado!
    echo Crie o ambiente virtual antes de executar.
    pause
    exit /b 1
)

echo Iniciando dashboard...
".venv\Scripts\python.exe" -m src.dashboard.app

if errorlevel 1 (
    echo.
    echo Ocorreu um erro ao executar o aplicativo.
    pause
)
