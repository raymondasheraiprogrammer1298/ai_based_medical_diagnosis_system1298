#Requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$FrontendDir = Join-Path $ProjectRoot "frontend"
$ViteConfig  = Join-Path $FrontendDir "vite.config.js"
$CondaEnv    = "med-ai-tf"

function Get-FreeTcpPort {
    param([int[]]$Candidates = @(8001, 8002, 8010, 8050, 8081, 8123, 8899))
    foreach ($port in $Candidates) {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $port)
        try {
            $listener.Start()
            $listener.Stop()
            return $port
        } catch {
            continue
        }
    }
    $ephemeral = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
    $ephemeral.Start()
    $port = ($ephemeral.LocalEndpoint).Port
    $ephemeral.Stop()
    return $port
}

$ApiPort = Get-FreeTcpPort
Write-Host "Selected free FastAPI port: $ApiPort" -ForegroundColor Cyan

$ViteContent = @"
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

Set-Content -Path $ViteConfig -Value $ViteContent -Encoding UTF8
Write-Host "Updated $ViteConfig proxy target -> http://127.0.0.1:$ApiPort" -ForegroundColor Green

$BackendCmd  = "Set-Location '$ProjectRoot'; conda activate $CondaEnv; uvicorn backend.api.main:app --host 127.0.0.1 --port $ApiPort --reload"
$FrontendCmd = "Set-Location '$FrontendDir'; npm run dev -- --port 5173"

Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", $BackendCmd -WorkingDirectory $ProjectRoot
Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", $FrontendCmd -WorkingDirectory $FrontendDir

Start-Sleep -Seconds 3
Start-Process "http://localhost:5173"
