@echo off
echo ===============================================
echo   CONFIGURACION DE VARIABLES DE ENTORNO DERIV
echo ===============================================
echo.
echo Este script configurara las variables de entorno 
echo para el token de Deriv de forma permanente en Windows.
echo.

REM Valores de las credenciales
set DERIV_TOKEN=3vuW8vrzSDlaiOi
set DERIV_ACCOUNT=VRTC14353449
set DERIV_USER=101392

echo Configurando variables de entorno del usuario:
echo - DERIV_API_TOKEN = %DERIV_TOKEN%
echo - DERIV_ACCOUNT_ID = %DERIV_ACCOUNT%
echo - DERIV_USER_ID = %DERIV_USER%
echo.

echo ¿Deseas continuar? (S/N)
set /p confirm=

if /i "%confirm%" NEQ "S" (
    echo Operacion cancelada.
    pause
    exit /b
)

echo.
echo Configurando variables de entorno...

REM Configurar variables de entorno del usuario
setx DERIV_API_TOKEN "%DERIV_TOKEN%" > nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ DERIV_API_TOKEN configurado
) else (
    echo ❌ Error configurando DERIV_API_TOKEN
)

setx DERIV_ACCOUNT_ID "%DERIV_ACCOUNT%" > nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ DERIV_ACCOUNT_ID configurado
) else (
    echo ❌ Error configurando DERIV_ACCOUNT_ID
)

setx DERIV_USER_ID "%DERIV_USER%" > nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ DERIV_USER_ID configurado
) else (
    echo ❌ Error configurando DERIV_USER_ID
)

REM Configurar variables adicionales opcionales
setx DERIV_HTTP_TIMEOUT "10" > nul
echo ✅ DERIV_HTTP_TIMEOUT configurado (10 segundos)

setx DERIV_WS_APP_ID "1089" > nul
echo ✅ DERIV_WS_APP_ID configurado (1089)

echo.
echo ================================================
echo           CONFIGURACION COMPLETADA
echo ================================================
echo.
echo Las variables de entorno han sido configuradas
echo para el usuario actual. Las variables estaran
echo disponibles en nuevas ventanas de terminal.
echo.
echo Variables configuradas:
echo - DERIV_API_TOKEN = %DERIV_TOKEN%
echo - DERIV_ACCOUNT_ID = %DERIV_ACCOUNT%
echo - DERIV_USER_ID = %DERIV_USER%
echo - DERIV_HTTP_TIMEOUT = 10
echo - DERIV_WS_APP_ID = 1089
echo.
echo IMPORTANTE:
echo 1. Cierra y abre nuevamente VS Code/Terminal
echo 2. Las variables estaran disponibles en Python con:
echo    import os
echo    token = os.getenv('DERIV_API_TOKEN')
echo.
echo Para verificar que funcionan, ejecuta:
echo python -c "import os; print('Token:', os.getenv('DERIV_API_TOKEN'))"
echo.
pause