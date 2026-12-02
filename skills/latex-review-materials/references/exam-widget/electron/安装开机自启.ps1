# Install auto-start for Exam Command Center (current user, no admin).

$ErrorActionPreference = "Stop"
$app = $PSScriptRoot
$exe = Join-Path $app "node_modules\electron\dist\electron.exe"
$runKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
$value = "`"$exe`" `"$app`""

if (-not (Test-Path $exe)) {
    throw "Electron not found: $exe`nRun: cd `"$app`"; npm install electron@45.5.0"
}
New-Item -Path $runKey -Force | Out-Null
Set-ItemProperty -Path $runKey -Name "ExamWidget" -Value $value
Write-Host "Auto-start installed: ExamWidget"
Write-Host $value

Start-Process -FilePath $exe -ArgumentList "`"$app`""
Write-Host "Widget started."
