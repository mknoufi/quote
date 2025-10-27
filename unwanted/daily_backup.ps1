# daily_backup.ps1 - Simple scheduled backup for quotes.db
$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Db = Join-Path $AppDir "quotes.db"
$Backups = Join-Path $AppDir "backups"
New-Item -ItemType Directory -Force -Path $Backups | Out-Null
$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$Dst = Join-Path $Backups ("db_" + $ts + ".sqlite")
Copy-Item $Db $Dst -Force

# Retention: keep last 30
Get-ChildItem $Backups -Filter "db_*.sqlite" | Sort-Object LastWriteTime -Descending | Select-Object -Skip 30 | Remove-Item -Force
