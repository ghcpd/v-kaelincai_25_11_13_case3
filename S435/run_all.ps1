$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location "$here\Project_A_FlickerUI"
./run_tests.ps1
Pop-Location
Push-Location "$here\Project_B_SmoothUI"
./run_tests.ps1
Pop-Location
# copy results
New-Item -ItemType Directory -Path "$here\shared_artifacts\results" -Force | Out-Null
Copy-Item "$here\Project_A_FlickerUI\results\*" -Destination "$here\shared_artifacts\results" -Force -ErrorAction SilentlyContinue
Copy-Item "$here\Project_B_SmoothUI\results\*" -Destination "$here\shared_artifacts\results" -Force -ErrorAction SilentlyContinue
& python "$here\compare_results.py"
