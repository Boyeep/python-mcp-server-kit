$ErrorActionPreference = "Stop"
$Python = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $Python)) {
    throw "Missing .venv. Follow the README quick start first."
}

& $Python -m uvicorn mcp_server_kit.app:app --host 127.0.0.1 --port 8000 --reload
