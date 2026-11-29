# 🚀 INICIADOR MÁGICO DE LÚA MILANO

Write-Host "🌙 Iniciando Lúa Milano..." -ForegroundColor Cyan

# 1. Iniciar el Backend (Python) en una ventana minimizada para que no estorbe
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd C:\Users\WASSER\OneDrive\Desktop\LUAMILAN\backend; .\venv\Scripts\activate; python -m uvicorn main:app --reload" -WindowStyle Minimized

# 2. Esperar 2 segundos a que el cerebro despierte
Start-Sleep -Seconds 2

# 3. Abrir la página web directamente en tu navegador
Start-Process "C:\Users\WASSER\OneDrive\Desktop\LUAMILAN\index.html"

Write-Host "✅ ¡Página abierta! Revisa tu navegador." -ForegroundColor Green