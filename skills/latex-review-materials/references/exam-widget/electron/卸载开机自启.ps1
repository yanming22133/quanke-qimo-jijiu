# Remove auto-start for Exam Command Center.

$runKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
if (Get-ItemProperty -Path $runKey -Name "ExamWidget" -ErrorAction SilentlyContinue) {
    Remove-ItemProperty -Path $runKey -Name "ExamWidget"
    Write-Host "Auto-start removed: ExamWidget"
} else {
    Write-Host "ExamWidget auto-start not found."
}
