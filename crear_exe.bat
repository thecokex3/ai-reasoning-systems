@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Ejecuta primero instalar_y_ejecutar.bat
    pause
    exit /b 1
)
echo Instalando PyInstaller, solo necesario para compilar el EXE...
".venv\Scripts\python.exe" -m pip install "pyinstaller>=6,<7"
if errorlevel 1 goto ERROR
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --console --name SistemasDeRazonamiento sistemas_razonamiento.py
if errorlevel 1 goto ERROR
echo Ejecutable generado en dist\SistemasDeRazonamiento.exe
pause
exit /b 0
:ERROR
echo No se pudo generar el EXE; comprueba los mensajes anteriores.
pause
exit /b 1
