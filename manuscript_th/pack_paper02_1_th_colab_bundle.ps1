# pack_paper02_1_th_colab_bundle.ps1 — PowerShell 5.1 POSIX-Slash ZIP Packer for Paper 2.1 Step 4A (Thai XeLaTeX)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PaperDir  = Split-Path -Parent $ScriptDir
$OutZip    = Join-Path $ScriptDir "paper02_1_th_colab_bundle.zip"
$Summary   = Join-Path $PaperDir "results_p21\results\summary_metrics_p21.json"

$FilesToPack = @(
    @{ Src = (Join-Path $ScriptDir "main_th.tex");                  Dst = "main_th.tex" },
    @{ Src = (Join-Path $ScriptDir "references.bib");               Dst = "references.bib" },
    @{ Src = (Join-Path $ScriptDir "plot_paper02_1_figures_th.py"); Dst = "plot_paper02_1_figures_th.py" },
    @{ Src = (Join-Path $ScriptDir "compile_paper02_1_th_pdf_colab.py"); Dst = "compile_paper02_1_th_pdf_colab.py" },
    @{ Src = $Summary;                                              Dst = "summary_metrics_p21.json" }
)

foreach ($item in $FilesToPack) {
    if (-not (Test-Path -LiteralPath $item.Src)) {
        throw "Missing required file: $($item.Src)"
    }
}

if (Test-Path -LiteralPath $OutZip) { Remove-Item -LiteralPath $OutZip -Force }

$zip = [System.IO.Compression.ZipFile]::Open($OutZip, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($item in $FilesToPack) {
        $entryName = ($item.Dst -replace '\\', '/')
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
            $zip, $item.Src, $entryName, [System.IO.Compression.CompressionLevel]::Optimal
        ) | Out-Null
    }
} finally {
    $zip.Dispose()
}

Write-Host "[PASS] Packed POSIX-slash Step 4A Colab bundle -> $OutZip"
