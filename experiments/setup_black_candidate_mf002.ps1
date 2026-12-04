param(
    [Parameter(Mandatory = $true)]
    [string]$Destination
)

$ErrorActionPreference = "Stop"

$Repository = "https://github.com/psf/black.git"
$ExpectedCommit = "300d1d8f82a463f5e67971df5950f7643b22b8a3"

$Git = Get-Command git -ErrorAction Stop
$UV = Get-Command uv -ErrorAction Stop

$Destination = [System.IO.Path]::GetFullPath($Destination)

$Requirements = Join-Path $PSScriptRoot "requirements-black.txt"

if (-not (Test-Path $Requirements)) {
    throw "Black requirements file not found."
}

if (Test-Path $Destination) {
    throw "Destination already exists. No files were modified."
}

$Parent = Split-Path $Destination -Parent

New-Item -ItemType Directory -Force -Path $Parent | Out-Null

Write-Host "Cloning official Black repository..."

& $Git.Source clone --no-checkout $Repository $Destination

if ($LASTEXITCODE -ne 0) {
    throw "Git clone failed."
}

Write-Host "Configuring deterministic line endings..."

& $Git.Source -C $Destination config --local core.autocrlf true

if ($LASTEXITCODE -ne 0) {
    throw "Git line ending configuration failed."
}

Write-Host "Checking out authorized commit..."

& $Git.Source -C $Destination checkout --detach $ExpectedCommit

if ($LASTEXITCODE -ne 0) {
    throw "Git checkout failed."
}

$ActualCommit = (
    & $Git.Source -C $Destination rev-parse HEAD
).Trim()

if ($ActualCommit -ne $ExpectedCommit) {
    throw "Unexpected Black commit."
}

Write-Host "Creating Python 3.12.16 environment..."

$Venv = Join-Path $Destination ".venv"

& $UV.Source venv --python 3.12.16 $Venv

if ($LASTEXITCODE -ne 0) {
    throw "Virtual environment creation failed."
}

$Python = Join-Path $Venv "Scripts\python.exe"

Write-Host "Installing pinned dependencies..."

& $UV.Source pip install --python $Python -r $Requirements

if ($LASTEXITCODE -ne 0) {
    throw "Dependency installation failed."
}

Write-Host "Installing Black in editable mode..."

& $UV.Source pip install --python $Python --no-deps -e $Destination

if ($LASTEXITCODE -ne 0) {
    throw "Black installation failed."
}

$Target = Join-Path $Destination "src\black\comments.py"

if (-not (Test-Path $Target)) {
    throw "Expected Black source file not found."
}

Write-Host "Verifying installed environment..."

& $Python -c "import black, pytest; print('Black:', black.__file__); print('Pytest:', pytest.__version__)"

if ($LASTEXITCODE -ne 0) {
    throw "Environment verification failed."
}

Write-Host ""
Write-Host "SUCCESS: Black candidate environment prepared."
Write-Host "Commit: $ActualCommit"
Write-Host "Location: $Destination"
