# Script para organizar fotos de Lúa Milano
# Uso: .\organizar-fotos.ps1

$base = "C:\Users\WASSER\OneDrive\Desktop\LUAMILAN"

# Crear carpetas si no existen
@("images/hero", "images/products", "images/lifestyle", "images/logo", "videos") | ForEach-Object {
    New-Item -ItemType Directory -Force -Path "$base/$_" | Out-Null
}

Write-Host "✅ Carpetas listas. Ahora mueve tus fotos manualmente o usa este script como guía." -ForegroundColor Green
Write-Host "`n📁 Estructura creada en: $base" -ForegroundColor Cyan