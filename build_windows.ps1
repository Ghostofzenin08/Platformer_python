$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Project environment not found. Create .venv and install requirements-build.txt first."
}

$assets = Join-Path $root "assets"
$main = Join-Path $root "main.py"
$buildId = [DateTime]::UtcNow.ToString("yyyyMMdd-HHmmss")
$buildRoot = Join-Path $root (
    "build\pyinstaller-" + $buildId + "-" + [Guid]::NewGuid().ToString("N")
)
$dist = Join-Path $buildRoot "dist"
$work = Join-Path $buildRoot "work"
$spec = Join-Path $buildRoot "spec"

& $python -m PyInstaller `
    --noconfirm `
    --windowed `
    --onedir `
    --name "MaskDudeFireRun" `
    --add-data "$assets;assets" `
    --distpath $dist `
    --workpath $work `
    --specpath $spec `
    $main
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE."
}

$app = Join-Path $dist "MaskDudeFireRun"
Copy-Item -LiteralPath (Join-Path $root "LICENSE") -Destination $app -Force
Copy-Item -LiteralPath (Join-Path $root "release\README.txt") -Destination $app -Force
Copy-Item -LiteralPath (Join-Path $root "release\CREDITS.txt") -Destination $app -Force

$release = Join-Path $root "release"
$archive = Join-Path $release "MaskDudeFireRun-Windows-$buildId.zip"
$archiveCreated = $false
for ($attempt = 1; $attempt -le 3; $attempt++) {
    try {
        Compress-Archive -Path $app -DestinationPath $archive -Force `
            -ErrorAction Stop
        $archiveCreated = $true
        break
    } catch {
        if ($attempt -eq 3) {
            throw
        }
        Start-Sleep -Seconds $attempt
    }
}

if (-not $archiveCreated) {
    throw "Unable to create the Windows release archive."
}

Write-Output "Windows bundle created: $archive"
