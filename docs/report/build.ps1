# Script ho tro build bao cao mon Lap trinh thiet bi di dong tu thu muc docs/report/ bang PowerShell tren Windows.
#
# Cach dung tu thu muc docs/report/:
#   .\build.ps1                              # Mac dinh build latex\bao-cao.tex
#   .\build.ps1 slide-bao-cao.tex            # Build slide bao cao
#   .\build.ps1 bao-cao.tex slide-bao-cao.tex # Build ca bao cao va slide

param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$TexFiles = @("bao-cao.tex")
)

$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$latexDir = Join-Path $PSScriptRoot "latex"

if (!(Test-Path $latexDir)) {
    Write-Error "Khong tim thay thu muc docs/report/latex/."
    exit 1
}

Write-Host "==> Chuyen vao thu muc docs/report/latex de thuc hien bien dich..." -ForegroundColor Cyan
Push-Location $latexDir
try {
    .\scripts\build.ps1 @TexFiles
} finally {
    Pop-Location
}

Write-Host "`n==> Hoan tat! File PDF dau ra nam tai:" -ForegroundColor Green
foreach ($tex in $TexFiles) {
    $base = [System.IO.Path]::GetFileNameWithoutExtension($tex)
    $pdfPath = Join-Path $latexDir "outputs\$base.pdf"
    if (Test-Path $pdfPath) {
        Write-Host "    -> $pdfPath" -ForegroundColor Yellow
    }
}
