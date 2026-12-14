@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "RESULT=1"
if not exist "main.py" goto pasta_invalida
if not exist "pyproject.toml" goto pasta_invalida
if not exist "uv.lock" goto pasta_invalida

echo ========================================
echo Inspecao de PCB - Inicializacao Windows
echo ========================================

uv --version >nul 2>&1
if not errorlevel 1 (
    set "UV_CMD=uv"
    goto executar
)
py -3 -m uv --version >nul 2>&1
if not errorlevel 1 (
    set "UV_CMD=py -3 -m uv"
    goto executar
)
python -m uv --version >nul 2>&1
if not errorlevel 1 (
    set "UV_CMD=python -m uv"
    goto executar
)

py -3 -m pip --version >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=py -3"
    goto instalar
)
python -m pip --version >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=python"
    goto instalar
)
echo Python com pip ou uv nao encontrado.
echo Instale o Python 3.11 de 64 bits em https://www.python.org/downloads/
echo ou o uv seguindo https://docs.astral.sh/uv/getting-started/installation/
goto falha

:instalar
echo Instalando uv para gerenciar o ambiente isolado...
%PY_CMD% -m pip install --user uv
if errorlevel 1 goto falha
set "UV_CMD=%PY_CMD% -m uv"
%UV_CMD% --version
if errorlevel 1 goto falha

:executar
echo Preparando o ambiente Python 3.11 conforme uv.lock...
%UV_CMD% sync --locked --python 3.11
if errorlevel 1 goto falha
echo Iniciando a aplicacao...
if not exist ".venv\Scripts\python.exe" goto falha
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto falha
set "RESULT=0"
goto fim

:pasta_invalida
echo Coloque este arquivo na raiz do projeto, ao lado de main.py e uv.lock.
goto falha

:falha
echo.
echo A inicializacao falhou. Confira as mensagens acima.
echo Na primeira execucao, e necessario acesso a internet.
pause

:fim
popd
exit /b %RESULT%
