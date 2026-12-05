$ErrorActionPreference = "Stop"

$projectRoot = $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$pgzeroData = Join-Path $projectRoot ".venv\Lib\site-packages\pgzero\data"

if (-not (Test-Path $python)) {
    throw "Create the project virtual environment and install requirements-build.txt first."
}
if (-not (Test-Path (Join-Path $pgzeroData "icon.png"))) {
    throw "Pygame Zero runtime data was not found. Install the project requirements first."
}

Push-Location $projectRoot
try {
    & $python -m PyInstaller `
        --noconfirm `
        --clean `
        --windowed `
        --onedir `
        --name "Pacman" `
        --add-data "main.py;." `
        --add-data "images;images" `
        --add-data "levels;levels" `
        --add-data "$pgzeroData;pgzero\data" `
        "run_game.py"

    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller failed with exit code $LASTEXITCODE."
    }

    $releaseDirectory = Join-Path $projectRoot "dist\Pacman"
    $archive = Join-Path $projectRoot "dist\Pacman-Windows.zip"
    Copy-Item -LiteralPath (Join-Path $projectRoot "README.md") -Destination (Join-Path $releaseDirectory "README.md") -Force

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    if (Test-Path $archive) {
        Remove-Item -LiteralPath $archive -Force
    }
    [System.IO.Compression.ZipFile]::CreateFromDirectory(
        $releaseDirectory,
        $archive,
        [System.IO.Compression.CompressionLevel]::Optimal,
        $false
    )

    $zip = [System.IO.Compression.ZipFile]::OpenRead($archive)
    try {
        $entries = @($zip.Entries | ForEach-Object { $_.FullName.Replace("\", "/") })
        foreach ($requiredFile in @(
            "Pacman.exe",
            "README.md",
            "_internal/main.py",
            "_internal/pgzero/data/icon.png",
            "_internal/images/pacman_r.png",
            "_internal/levels/level-1.txt"
        )) {
            if ($entries -notcontains $requiredFile) {
                throw "Release archive is missing $requiredFile."
            }
        }
    }
    finally {
        $zip.Dispose()
    }

    Write-Output "Created $archive"
}
finally {
    Pop-Location
}
