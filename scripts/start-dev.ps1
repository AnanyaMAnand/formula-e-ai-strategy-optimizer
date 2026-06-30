$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonCandidates = @(
    (Join-Path $projectRoot "venv\Scripts\python.exe"),
    (Join-Path $projectRoot ".venv\Scripts\python.exe")
)
$python = $pythonCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $python) {
    throw "No virtual environment found. Create 'venv' and install backend/requirements.txt first."
}

$api = Start-Process `
    -FilePath $python `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory (Join-Path $projectRoot "backend") `
    -WindowStyle Hidden `
    -PassThru

try {
    Write-Host "Starting Formula E API on http://localhost:8000 ..."
    $healthy = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        Start-Sleep -Milliseconds 500
        try {
            Invoke-RestMethod -TimeoutSec 2 "http://127.0.0.1:8000/health" | Out-Null
            $healthy = $true
            break
        }
        catch {
            if ($api.HasExited) {
                throw "The API process exited during startup."
            }
        }
    }
    if (-not $healthy) {
        throw "The API did not become healthy within 15 seconds."
    }

    Write-Host "API ready. Starting dashboard on http://localhost:3000 ..."
    npm --prefix (Join-Path $projectRoot "frontend") run dev
}
finally {
    if ($api -and -not $api.HasExited) {
        Stop-Process -Id $api.Id
    }
}
