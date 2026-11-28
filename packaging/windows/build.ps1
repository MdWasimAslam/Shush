param(
    [string]$InnoCompiler = (Join-Path $PSScriptRoot '..\..\.venv\inno-compiler\ISCC.exe')
)

$ErrorActionPreference = 'Stop'
$compilerPath = (Resolve-Path -LiteralPath $InnoCompiler).Path
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path

Push-Location -LiteralPath $projectRoot
try {
    $running = Get-Process Shush -ErrorAction SilentlyContinue
    if ($running) {
        $running | Stop-Process -Force -ErrorAction SilentlyContinue
        $running | Wait-Process -Timeout 5 -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 300
    }
    $projectPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
    $appVersion = & $projectPython -c "import sys, tomllib; print(tomllib.load(open(sys.argv[1], 'rb'))['project']['version'])" pyproject.toml
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the Shush version.' }

    & $projectPython -m PyInstaller --noconfirm packaging/windows/Shush.spec
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed to build Shush.' }

    & $compilerPath "/DAppVersion=$appVersion" packaging/windows/Shush.iss
    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed to build the installer.' }

    $installer = Join-Path $projectRoot "dist\Shush-$appVersion-Windows-x64-Setup.exe"
    Get-FileHash -LiteralPath $installer -Algorithm SHA256
} finally {
    Pop-Location
}
