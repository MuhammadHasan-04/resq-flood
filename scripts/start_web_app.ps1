# Start the ResQFlood web app from Windows (PowerShell). The model runs inside WSL.
#   .\scripts\start_web_app.ps1          then open http://localhost:8000
$repo = (Resolve-Path "$PSScriptRoot\..").Path
$wsl = "/mnt/" + $repo.Substring(0,1).ToLower() + ($repo.Substring(2) -replace '\','/')
Write-Host "Starting ResQFlood at http://localhost:8000 (Ctrl+C to stop)"
wsl -e bash -lc "cd '$wsl' && bash scripts/start_web_app.sh"
