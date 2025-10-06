# Script PowerShell para configurar variables de entorno de Deriv
# Ejecutar como: .\setup_env_vars.ps1

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "   CONFIGURACION DE VARIABLES DE ENTORNO DERIV" -ForegroundColor Cyan  
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Credenciales del usuario
$DerivToken = "3vuW8vrzSDlaiOi"
$DerivAccount = "VRTC14353449" 
$DerivUser = "101392"

Write-Host "Este script configurara las siguientes variables:" -ForegroundColor Yellow
Write-Host "- DERIV_API_TOKEN = $DerivToken" -ForegroundColor White
Write-Host "- DERIV_ACCOUNT_ID = $DerivAccount" -ForegroundColor White
Write-Host "- DERIV_USER_ID = $DerivUser" -ForegroundColor White
Write-Host ""

$confirm = Read-Host "¿Deseas continuar? (S/N)"
if ($confirm -ne "S" -and $confirm -ne "s") {
    Write-Host "Operacion cancelada." -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit
}

Write-Host ""
Write-Host "Configurando variables de entorno del usuario..." -ForegroundColor Green

try {
    # Configurar variables principales
    [Environment]::SetEnvironmentVariable("DERIV_API_TOKEN", $DerivToken, "User")
    Write-Host "✅ DERIV_API_TOKEN configurado" -ForegroundColor Green
    
    [Environment]::SetEnvironmentVariable("DERIV_ACCOUNT_ID", $DerivAccount, "User") 
    Write-Host "✅ DERIV_ACCOUNT_ID configurado" -ForegroundColor Green
    
    [Environment]::SetEnvironmentVariable("DERIV_USER_ID", $DerivUser, "User")
    Write-Host "✅ DERIV_USER_ID configurado" -ForegroundColor Green
    
    # Variables adicionales
    [Environment]::SetEnvironmentVariable("DERIV_HTTP_TIMEOUT", "10", "User")
    Write-Host "✅ DERIV_HTTP_TIMEOUT configurado (10 segundos)" -ForegroundColor Green
    
    [Environment]::SetEnvironmentVariable("DERIV_WS_APP_ID", "1089", "User")
    Write-Host "✅ DERIV_WS_APP_ID configurado (1089)" -ForegroundColor Green
    
    # Actualizar variables en la sesion actual
    $env:DERIV_API_TOKEN = $DerivToken
    $env:DERIV_ACCOUNT_ID = $DerivAccount
    $env:DERIV_USER_ID = $DerivUser
    $env:DERIV_HTTP_TIMEOUT = "10"
    $env:DERIV_WS_APP_ID = "1089"
    
    Write-Host ""
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host "           CONFIGURACION COMPLETADA" -ForegroundColor Cyan
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Variables configuradas exitosamente:" -ForegroundColor Green
    Write-Host "- DERIV_API_TOKEN = $DerivToken" -ForegroundColor White
    Write-Host "- DERIV_ACCOUNT_ID = $DerivAccount" -ForegroundColor White  
    Write-Host "- DERIV_USER_ID = $DerivUser" -ForegroundColor White
    Write-Host "- DERIV_HTTP_TIMEOUT = 10" -ForegroundColor White
    Write-Host "- DERIV_WS_APP_ID = 1089" -ForegroundColor White
    Write-Host ""
    
    Write-Host "IMPORTANTE:" -ForegroundColor Yellow
    Write-Host "1. Las variables estan disponibles AHORA en esta sesion" -ForegroundColor White
    Write-Host "2. Para nuevas ventanas de terminal, reinicia VS Code" -ForegroundColor White
    Write-Host "3. Las variables se mantendran despues de reiniciar" -ForegroundColor White
    Write-Host ""
    
    # Verificar que funcionan
    Write-Host "Verificando configuracion..." -ForegroundColor Yellow
    Write-Host "Token verificado: $($env:DERIV_API_TOKEN.Substring(0,10))..." -ForegroundColor Green
    Write-Host ""
    
    Write-Host "Para usar en Python:" -ForegroundColor Yellow
    Write-Host "import os" -ForegroundColor Gray
    Write-Host "token = os.getenv('DERIV_API_TOKEN')" -ForegroundColor Gray
    Write-Host ""
    
} catch {
    Write-Host "❌ Error configurando variables: $($_.Exception.Message)" -ForegroundColor Red
}

Read-Host "Presiona Enter para salir"