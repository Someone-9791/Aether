# Quick Backup Verification
$backupDir = Get-ChildItem "backup\workspace_backup_*" | Sort-Object LastWriteTime -Descending | Select-Object -First 1

Write-Host "Checking backup: $($backupDir.Name)" -ForegroundColor Cyan

$items = @(
    ".vscode\settings.json",
    ".vscode\keybindings.json", 
    "requirements.txt",
    "pyvenv.cfg",
    "config",
    "restore.ps1"
)

foreach ($item in $items) {
    if (Test-Path "$($backupDir.FullName)\$item") {
        Write-Host "✅ $item" -ForegroundColor Green
    } else {
        Write-Host "❌ $item" -ForegroundColor Red
    }
}

Write-Host "Backup verification complete!" -ForegroundColor Yellow