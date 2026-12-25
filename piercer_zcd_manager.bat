@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
set "ROOT=%~dp0"

:MENU
cls
echo ==================================================================
echo   Piercer VISE ZCD Packer ^& Unlocker (v2.0.0)
echo   Destrava o limite de 1.024 animacoes no VISE (ate ~21.592 .zcd!)
echo ==================================================================
echo.
echo   [1] DESTRAVAR LIMITE 1.024 ^(gera catalogo Luau p/ TODOS os .zcd^)
echo   [2] Auditar pasta de .zcd ^(ver total, categorias e partes orfas^)
echo   [3] Isolar partes orfas quebradas ^(__1ofN incompletos^)
echo   [4] Restaurar arquivos isolados de _disabled_overflow
echo   [0] Sair
echo.
echo   Discord: https://discord.gg/framezerodevelopment
echo   Loja   : https://framezero.store
echo.
set /p "OPT=Escolha uma opcao: "

if "%OPT%"=="0" exit /b 0

echo.
set /p "DIR=Cole o caminho da pasta do seu runner VODKA/VISE ^(ex: ...\vodka-win64^): "
set "DIR=%DIR:"=%"
if "%DIR%"=="" (
    echo [ERRO] Caminho vazio.
    pause
    goto MENU
)

if "%OPT%"=="1" (
    py "%ROOT%piercer_zcd_packer.py" unlock "%DIR%"
    pause
    goto MENU
)
if "%OPT%"=="2" (
    py "%ROOT%piercer_zcd_packer.py" audit "%DIR%"
    pause
    goto MENU
)
if "%OPT%"=="3" (
    py "%ROOT%piercer_zcd_packer.py" clean-orphans "%DIR%"
    pause
    goto MENU
)
if "%OPT%"=="4" (
    py "%ROOT%piercer_zcd_packer.py" restore "%DIR%"
    pause
    goto MENU
)

goto MENU
