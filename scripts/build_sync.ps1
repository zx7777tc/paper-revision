<#
.SYNOPSIS
  Compile the paper with latexmk, then jump to the edited source line in SumatraPDF.

.DESCRIPTION
  Windows counterpart of scripts/build_sync.sh.
  Run it from the paper repository root (the folder that contains main.tex).

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File scripts/build_sync.ps1 -Source sections/evaluation.tex -Line 12
#>
param(
    [string]$Source = "sections/evaluation.tex",
    [int]$Line = 1,
    [string]$Main = "main.tex",
    [switch]$NoJump
)

# Keep default error handling: native tools (latexmk) may print to stderr and
# must not be turned into terminating errors.
$ErrorActionPreference = "Continue"

function Find-Sumatra {
    $cmd = Get-Command "SumatraPDF.exe" -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $candidates = @(
        (Join-Path $env:ProgramFiles "SumatraPDF\SumatraPDF.exe"),
        (Join-Path ${env:ProgramFiles(x86)} "SumatraPDF\SumatraPDF.exe"),
        (Join-Path $env:LOCALAPPDATA "SumatraPDF\SumatraPDF.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\SumatraPDF\SumatraPDF.exe"),
        (Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links\SumatraPDF.exe")
    )
    foreach ($p in $candidates) {
        if ($p -and (Test-Path -LiteralPath $p)) { return $p }
    }
    return $null
}

if (-not (Test-Path -LiteralPath $Main)) {
    Write-Host "[build_sync] ERROR: main file not found: $Main" -ForegroundColor Red
    Write-Host "  Run this script from the paper repository root, or pass -Main <path\to\main.tex>."
    exit 2
}

$latexmk = Get-Command "latexmk" -ErrorAction SilentlyContinue
if (-not $latexmk) {
    Write-Host "[build_sync] ERROR: latexmk was not found in PATH." -ForegroundColor Red
    Write-Host "  Install a TeX distribution that ships latexmk, then reopen the terminal:"
    Write-Host "    TeX Live (recommended, includes latexmk + perl): https://www.tug.org/texlive/"
    Write-Host "    MiKTeX: winget install --id MiKTeX.MiKTeX   (then install 'latexmk' in MiKTeX Console)"
    exit 1
}

$mainPath = (Resolve-Path -LiteralPath $Main).Path
$mainDir  = Split-Path -Parent $mainPath
$mainName = Split-Path -Leaf $mainPath

Push-Location $mainDir
try {
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    & $latexmk.Source -pdf -synctex=1 -interaction=nonstopmode -halt-on-error $mainName
    $exitCode = $LASTEXITCODE
    $sw.Stop()
} finally {
    Pop-Location
}

if ($exitCode -ne 0) {
    Write-Host "[build_sync] latexmk failed (exit $exitCode). See the log next to $mainName." -ForegroundColor Red
    exit $exitCode
}

$pdfName = [System.IO.Path]::ChangeExtension($mainName, ".pdf")
$pdfPath = Join-Path $mainDir $pdfName
Write-Host ("[build_sync] latexmk OK in {0:N1}s -> {1}" -f $sw.Elapsed.TotalSeconds, $pdfPath)

if ($NoJump) { exit 0 }

$sumatra = Find-Sumatra
if (-not $sumatra) {
    Write-Host "[build_sync] SumatraPDF not found; skipping jump."
    Write-Host "  Install it with: winget install --id SumatraPDF.SumatraPDF"
    Write-Host "  Then open $pdfPath and jump manually to $Source line $Line."
    exit 0
}

Push-Location $mainDir
try {
    & $sumatra -reuse-instance -forward-search $Source $Line $pdfName
} finally {
    Pop-Location
}
Write-Host "[build_sync] jumped to $Source : $Line"
