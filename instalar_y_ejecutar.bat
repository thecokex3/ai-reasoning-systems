@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title EVA4 - Sistemas de Razonamiento
where py >nul 2>&1
if not errorlevel 1 (
    set "PY=py -3"
) else (
    where python >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Instala Python 3.10 o superior desde python.org
        pause
        exit /b 1
    )
    set "PY=python"
)
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creando entorno virtual...
    %PY% -m venv .venv
    if errorlevel 1 goto ERROR
)
echo [2/3] Instalando dependencia Rich...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto ERROR
echo [3/3] Iniciando sistemas de razonamiento...
".venv\Scripts\python.exe" sistemas_razonamiento.py
if errorlevel 1 goto ERROR
pause
exit /b 0
:ERROR
echo Error al instalar o ejecutar el programa. Revisa los mensajes anteriores.
pause
exit /b 1
