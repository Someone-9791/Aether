# Aether Launcher
# This launches Aether with administrator privileges

# Change to script directory (project root)
Set-Location -Path $PSScriptRoot

# Change to src/aether directory where main.py is located
Set-Location -Path "src\aether"

# Launch Aether
Write-Host "Launching Aether..." -ForegroundColor Cyan
python main.py

# Keep window open if there's an error
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nAether exited with error code: $LASTEXITCODE" -ForegroundColor Red
    Write-Host "Press any key to exit..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}
