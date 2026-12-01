# pack_paper02_1_en_colab_bundle.ps1 — PowerShell 5.1 POSIX-Slash ZIP Packer for Paper 2.1 Step 4B (English pdflatex)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PaperDir  = Split-Path -Parent $ScriptDir
$OutZip    = Join-Path $ScriptDir "paper02_1_en_colab_bundle.zip"
$FigDir    = Join-Path $PaperDir "results_p21\figures"

$FilesToPack = @(
    @{ Src = (Join-Path $ScriptDir "main.tex");                         Dst = "main.tex" },
    @{ Src = (Join-Path $ScriptDir "references.bib");                   Dst = "references.bib" },
    @{ Src = (Join-Path $ScriptDir "compile_paper02_1_en_pdf_colab.py"); Dst = "compile_paper02_1_en_pdf_colab.py" },
    @{ Src = (Join-Path $FigDir "fig1-dual-assurance-architecture.pdf"); Dst = "figures/fig1-dual-assurance-architecture.pdf" },
    @{ Src = (Join-Path $FigDir "fig2-layered-threat-tcb-boundary.pdf"); Dst = "figures/fig2-layered-threat-tcb-boundary.pdf" },
    @{ Src = (Join-Path $FigDir "fig3-lean4-proof-metrics-a1.pdf");      Dst = "figures/fig3-lean4-proof-metrics-a1.pdf" },
    @{ Src = (Join-Path $FigDir "fig4-binary-ct-matrix-ablation.pdf");   Dst = "figures/fig4-binary-ct-matrix-ablation.pdf" }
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

Write-Host "[PASS] Packed POSIX-slash Step 4B Colab bundle -> $OutZip"
