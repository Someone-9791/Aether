# Aether Workspace Backup Script
param(
    [string]$BackupPath = "backup\workspace_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
)

Write-Host "Creating Aether workspace backup..." -ForegroundColor Yellow

try {
    # Create backup directory
    New-Item -ItemType Directory -Path $BackupPath -Force | Out-Null
    
    # Backup .vscode configuration
    Write-Host "Backing up .vscode configuration..." -ForegroundColor Green
    Copy-Item ".vscode" -Destination "$BackupPath\.vscode" -Recurse -Force
    
    # Backup virtual environment requirements
    Write-Host "Backing up Python environment..." -ForegroundColor Green
    if (Test-Path ".venv") {
        Copy-Item ".venv\pyvenv.cfg" -Destination "$BackupPath\pyvenv.cfg" -Force
    }
    
    # Copy existing requirements
    Copy-Item "requirements_venv.txt" -Destination "$BackupPath\requirements.txt" -Force
    
    # Backup project configurations
    Write-Host "Backing up project configurations..." -ForegroundColor Green
    New-Item -ItemType Directory -Path "$BackupPath\config" -Force | Out-Null
    Copy-Item "config\*" -Destination "$BackupPath\config\" -Recurse -Force
    
    # Create simple restoration script
    $restoreScript = @'
# Restore Aether Workspace
Write-Host "Restoring Aether workspace..." -ForegroundColor Yellow

# Restore VS Code settings
if (Test-Path ".vscode") { Remove-Item ".vscode" -Recurse -Force }
Copy-Item ".vscode" -Destination ".vscode" -Recurse -Force

# Create virtual environment
if (Test-Path ".venv") { Remove-Item ".venv" -Recurse -Force }
python -m venv .venv
& ".venv\Scripts\Activate.ps1"
pip install --upgrade pip
pip install -r requirements.txt

# Restore configurations
if (-not (Test-Path "config")) { New-Item -ItemType Directory -Path "config" -Force }
Copy-Item "config\*" -Destination "config\" -Force

Write-Host "Workspace restored successfully!" -ForegroundColor Green
'@
    
    $restoreScript | Out-File -FilePath "$BackupPath\restore.ps1" -Encoding UTF8
    
    # Create README
    $readme = @"
# Aether Workspace Backup

Created: $(Get-Date)

## Contents
- .vscode/ - VS Code settings
- requirements.txt - Python packages  
- pyvenv.cfg - Virtual environment config
- config/ - Project configuration files
- restore.ps1 - Restoration script

## To Restore
1. Copy this folder to your new workspace
2. Run: .\restore.ps1
3. Test: tools\Launch Aether.bat
"@
    
    $readme | Out-File -FilePath "$BackupPath\README.md" -Encoding UTF8
    
    Write-Host "Backup created successfully at: $BackupPath" -ForegroundColor Green
    Get-ChildItem $BackupPath | ForEach-Object { Write-Host "  - $($_.Name)" -ForegroundColor Cyan }
    
} catch {
    Write-Error "Backup failed: $($_.Exception.Message)"
}