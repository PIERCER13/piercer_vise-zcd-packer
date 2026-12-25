@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
set "ROOT=%~dp0"

:MENU
cls
echo ==========================================================
echo   Piercer VISE ZCD Packer ^& Slot Manager (v1.0.0)
echo   GTA VI 1.0.2.1  ^|  VISE  ^|  GTA VI Multiplayer
echo ==========================================================
echo.
echo   [1] Auditar pasta de .zcd ^(ver slots X/1024 e partes orfas^)
echo   [2] Otimizar pasta ^(maximo de emotes completos em 1024 slots^)
echo   [3] Otimizar priorizando categorias ^(ex: dancas,poses,trends^)
echo   [4] Otimizar balanceado ^(mix proporcional de todas categorias^)
echo   [5] Restaurar arquivos movidos para _disabled_overflow
echo   [0] Sair
echo.
echo   Discord: https://discord.gg/framezerodevelopment
echo   Loja   : https://framezero.store
echo.
set /p "OPT=Escolha uma opcao: "

if "%OPT%"=="0" exit /b 0

echo.
set /p "DIR=Cole o caminho da pasta com .zcd ^(ex: ...\mods\stream\addon^): "
set "DIR=%DIR:"=%"
if "%DIR%"=="" (
    echo [ERRO] Caminho vazio.
    pause
    goto MENU
)

if "%OPT%"=="1" (
    py "%ROOT%piercer_zcd_packer.py" audit "%DIR%"
    pause
    goto MENU
)
if "%OPT%"=="2" (
    py "%ROOT%piercer_zcd_packer.py" optimize "%DIR%" --strategy max-emotes --limit 1024
    pause
    goto MENU
)
if "%OPT%"=="3" (
    set /p "CATS=Digite as categorias prioritarias ^(padrao: dancas,poses,trends,emotes^): "
    if "!CATS!"=="" set "CATS=dancas,poses,trends,emotes"
    py "%ROOT%piercer_zcd_packer.py" optimize "%DIR%" --strategy categories --categories "!CATS!" --limit 1024
    pause
    goto MENU
)
if "%OPT%"=="4" (
    py "%ROOT%piercer_zcd_packer.py" optimize "%DIR%" --strategy balanced --limit 1024
    pause
    goto MENU
)
if "%OPT%"=="5" (
    py "%ROOT%piercer_zcd_packer.py" restore "%DIR%"
    pause
    goto MENU
)

goto MENU
