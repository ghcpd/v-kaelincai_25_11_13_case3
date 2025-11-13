# PowerShell wrapper to run the bash run_all script
Set-StrictMode -Version Latest
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Push-Location $root
if (Get-Command bash -ErrorAction SilentlyContinue) {
    bash ./run_all.sh
} else {
    Write-Host 'Please run run_all.sh from a bash compatible shell (Git Bash) or install WSL.'
}
Pop-Location
