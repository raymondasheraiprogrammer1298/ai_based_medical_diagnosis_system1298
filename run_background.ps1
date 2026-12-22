#Requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = "C:\Users\wongt\ai_based_medical_diagnosis_system"
$LogDir = Join-Path $Root "logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$PythonExe = (conda run -n med-ai-tf python -c "import sys; print(sys.executable)").Trim()
if (-not (Test-Path $PythonExe)) {
    throw "Could not find med-ai-tf python.exe: $PythonExe"
}

$Listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
$Listener.Start()
$ApiPort = ($Listener.LocalEndpoint).Port
$Listener.Stop()

$ViteConfig = Join-Path $Root "frontend\vite.config.js"
$ViteBody = @"
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:$ApiPort",
        changeOrigin: true,
      },
    },
  },
});
"@
Set-Content -Path $ViteConfig -Value $ViteBody -Encoding UTF8

$BackendOut  = Join-Path $LogDir "backend.out.log"
$BackendErr  = Join-Path $LogDir "backend.err.log"
$FrontendOut = Join-Path $LogDir "frontend.out.log"
$FrontendErr = Join-Path $LogDir "frontend.err.log"

$UvicornArgs = @("-m", "uvicorn", "backend.api.main:app", "--host", "127.0.0.1", "--port", "$ApiPort")
Start-Process -FilePath $PythonExe -ArgumentList $UvicornArgs -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $BackendOut -RedirectStandardError $BackendErr

$NpmCmd = (Get-Command npm.cmd).Source
$ViteArgs = @("--prefix", (Join-Path $Root "frontend"), "run", "dev", "--", "--port", "5173")
Start-Process -FilePath $NpmCmd -ArgumentList $ViteArgs -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $FrontendOut -RedirectStandardError $FrontendErr

Start-Sleep -Seconds 3
Write-Host "Started FastAPI on http://127.0.0.1:$ApiPort and Vite on http://localhost:5173"
