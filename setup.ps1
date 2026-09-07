# ============================================================
# Runtime Comment Validator - Setup
# ============================================================

$ErrorActionPreference = "Stop"

# ------------------------------------------------------------
# 1. Get directory where setup.ps1 is located
# ------------------------------------------------------------

$setupDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Absolute path to the validator
$validatorPath = Join-Path $setupDir "runtime_comment_validator.py"
$validatorPath = [System.IO.Path]::GetFullPath($validatorPath)


# ------------------------------------------------------------
# 2. Verify validator exists
# ------------------------------------------------------------

if (-not (Test-Path -LiteralPath $validatorPath -PathType Leaf)) {
    Write-Host ""
    Write-Host "ERROR: Could not find:" -ForegroundColor Red
    Write-Host $validatorPath -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Make sure runtime_comment_validator.py is in the same"
    Write-Host "directory as setup.ps1."
    Write-Host ""
    exit 1
}


# ------------------------------------------------------------
# 3. Open Explorer and let user select global scripts folder
# ------------------------------------------------------------

Add-Type -AssemblyName System.Windows.Forms

$folderBrowser = New-Object System.Windows.Forms.FolderBrowserDialog

$folderBrowser.Description = @"
Select the directory where your global command files should be stored.

Example:
C:\Users\YourName\bin
"@

$folderBrowser.ShowNewFolderButton = $true

$result = $folderBrowser.ShowDialog()

if ($result -ne [System.Windows.Forms.DialogResult]::OK) {
    Write-Host ""
    Write-Host "Setup cancelled."
    Write-Host ""
    exit 0
}

$globalScriptsDir = [System.IO.Path]::GetFullPath(
    $folderBrowser.SelectedPath
)


# ------------------------------------------------------------
# 4. Create check.bat
# ------------------------------------------------------------

$checkBatPath = Join-Path $globalScriptsDir "check.bat"

$batContent = @"
@echo off
python "$validatorPath" %*
"@

Set-Content `
    -LiteralPath $checkBatPath `
    -Value $batContent `
    -Encoding ASCII


# ------------------------------------------------------------
# 5. Add global scripts directory to USER PATH
# ------------------------------------------------------------

$currentUserPath = [Environment]::GetEnvironmentVariable(
    "Path",
    "User"
)

if ([string]::IsNullOrWhiteSpace($currentUserPath)) {
    $pathEntries = @()
}
else {
    $pathEntries = $currentUserPath -split ";" |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
}

# Normalize paths for comparison
$normalizedExistingPaths = $pathEntries | ForEach-Object {
    try {
        [System.IO.Path]::GetFullPath($_).TrimEnd('\')
    }
    catch {
        $_.TrimEnd('\')
    }
}

$normalizedGlobalDir = $globalScriptsDir.TrimEnd('\')

if ($normalizedExistingPaths -notcontains $normalizedGlobalDir) {

    $newUserPath = (
        $pathEntries + $globalScriptsDir
    ) -join ";"

    [Environment]::SetEnvironmentVariable(
        "Path",
        $newUserPath,
        "User"
    )

    $pathWasChanged = $true
}
else {
    $pathWasChanged = $false
}


# ------------------------------------------------------------
# 6. Show result
# ------------------------------------------------------------

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host " Setup completed successfully" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

Write-Host "Validator:"
Write-Host "  $validatorPath"

Write-Host ""

Write-Host "Global command:"
Write-Host "  $checkBatPath"

Write-Host ""

if ($pathWasChanged) {
    Write-Host "Added to USER PATH:"
    Write-Host "  $globalScriptsDir"
}
else {
    Write-Host "Directory was already in USER PATH:"
    Write-Host "  $globalScriptsDir"
}

Write-Host ""
Write-Host "IMPORTANT:" -ForegroundColor Yellow
Write-Host "Close this terminal and open a NEW terminal."
Write-Host ""

Write-Host "Then you can use:"
Write-Host ""
Write-Host "  check aaaa.py" -ForegroundColor Cyan
Write-Host "  check .\folder\aaaa.py" -ForegroundColor Cyan
Write-Host "  check C:\full\path\aaaa.py" -ForegroundColor Cyan
Write-Host ""