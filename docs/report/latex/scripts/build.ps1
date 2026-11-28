# Build ban LaTeX cua bao cao mon Lap trinh thiet bi di dong bang PowerShell tren Windows.
# Dung xelatex + biber truc tiep.
# Cach dung (chay tu trong thu muc docs/report/latex/):
#   .\scripts\build.ps1 bao-cao.tex

param(
    [Parameter(Mandatory = $false, ValueFromRemainingArguments = $true)]
    [string[]]$TexFiles = @("bao-cao.tex")
)

$ErrorActionPreference = "Stop"

# Them MiKTeX vao PATH neu co
$MiktexPath = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64"
if (Test-Path $MiktexPath) {
    if ($env:PATH -notmatch [regex]::Escape($MiktexPath)) {
        $env:PATH = "$MiktexPath;$env:PATH"
    }
}

# Tao thu muc outputs neu chua co
if (!(Test-Path "outputs")) {
    New-Item -ItemType Directory -Path "outputs" | Out-Null
}

foreach ($tex in $TexFiles) {
    $base = [System.IO.Path]::GetFileNameWithoutExtension($tex)
    Write-Host "==> [BAO CAO] Build: $tex" -ForegroundColor Cyan

    & xelatex -interaction=nonstopmode -halt-on-error "$tex"
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Loi bien dich xelatex cho $tex"
        exit 1
    }

    if (Test-Path "$base.bcf") {
        Write-Host "==> [BAO CAO] Chay biber: $base" -ForegroundColor Yellow
        try {
            & biber "$base"
        } catch {
            Write-Warning "biber bao loi. Danh muc tai lieu tham khao co the trong neu .bib chua co muc nao."
        }
    }

    & xelatex -interaction=nonstopmode -halt-on-error "$tex"
    & xelatex -interaction=nonstopmode -halt-on-error "$tex"

    if (Test-Path "$base.pdf") {
        Move-Item "$base.pdf" -Destination "outputs\" -Force
        Write-Host "==> Da chuyen $base.pdf vao thu muc outputs/" -ForegroundColor Green
    }

    # Xoa cac file trung gian
    $exts = @("aux", "bbl", "bcf", "blg", "fdb_latexmk", "fls", "log", "nav", "out", "run.xml", "snm", "synctex.gz", "toc", "lof", "lot")
    foreach ($ext in $exts) {
        if (Test-Path "$base.$ext") {
            Remove-Item "$base.$ext" -Force -ErrorAction SilentlyContinue
        }
    }
}

Write-Host "`n[THANH CONG] Hoan tat bien dich bao cao! PDF nam trong outputs/." -ForegroundColor Green
