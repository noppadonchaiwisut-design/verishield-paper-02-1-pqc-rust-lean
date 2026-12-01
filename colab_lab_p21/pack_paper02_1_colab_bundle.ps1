<#
.SYNOPSIS
    Package Paper 2.1 (Rust-to-Lean 4 PQC & Constant-Time) Colab Lab Bundle (PowerShell 5.1)
.DESCRIPTION
    1. รัน scripts\scan_secrets.ps1 ตรวจความลับเฉพาะโฟลเดอร์ colab_lab_p21 (L4 Deterministic Safety Gate)
    2. รวบรวม shared-kernel/colab_nvme_runner.py, scripts/quota_guard.py และ papers/paper-02-pqc-crypto/colab_lab_p21/
       เป็นไฟล์ ZIP แปลงพาธ `/` (POSIX) สำหรับ Linux `unzip` บน Google Colab
    3. แยกขอบเขต 100% ไม่แตะไฟล์ของ Paper 2.2, STATE.md หรือ docs/02-deep-research-playbook.md
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\papers\paper-02-pqc-crypto\colab_lab_p21\pack_paper02_1_colab_bundle.ps1
#>
param(
    [string]$OutputZip = "papers\paper-02-pqc-crypto\colab_lab_p21\paper02_1_colab_lab_bundle.zip"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..")).Path
$labDir = Join-Path $repoRoot "papers\paper-02-pqc-crypto\colab_lab_p21"

Write-Host "=== [1/3] Running L4 Secret & PDPA Safety Gate on colab_lab_p21 ===" -ForegroundColor Cyan
& powershell -ExecutionPolicy Bypass -File (Join-Path $repoRoot "scripts\scan_secrets.ps1") -TargetPath $labDir
if ($LASTEXITCODE -ne 0) {
    throw "Secret scan failed! Aborting Paper 2.1 bundle creation."
}

Write-Host "=== [2/3] Staging Isolated Paper 2.1 Colab Bundle ===" -ForegroundColor Cyan
$stageDir = Join-Path ([System.IO.Path]::GetTempPath()) ("verishield_p21_stage_" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path (Join-Path $stageDir "scripts") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $stageDir "shared-kernel") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $stageDir "papers\paper-02-pqc-crypto\colab_lab_p21") -Force | Out-Null

Copy-Item -Path (Join-Path $repoRoot "scripts\quota_guard.py") -Destination (Join-Path $stageDir "scripts\quota_guard.py") -Force
Copy-Item -Path (Join-Path $repoRoot "shared-kernel\colab_nvme_runner.py") -Destination (Join-Path $stageDir "shared-kernel\colab_nvme_runner.py") -Force

Get-ChildItem -Path $labDir -File | Where-Object {
    $_.Extension -in @(".py", ".md", ".ipynb")
} | ForEach-Object {
    Copy-Item -Path $_.FullName -Destination (Join-Path $stageDir "papers\paper-02-pqc-crypto\colab_lab_p21\$($_.Name)") -Force
}

Write-Host "=== [3/3] Creating POSIX-Slash ZIP Archive for Linux Colab (unzip) ===" -ForegroundColor Cyan
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$destZip = Join-Path $repoRoot $OutputZip
if (Test-Path $destZip) {
    Remove-Item -Path $destZip -Force
}

$zipArchive = [System.IO.Compression.ZipFile]::Open($destZip, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    $stagedFiles = Get-ChildItem -Path $stageDir -Recurse -File
    foreach ($sf in $stagedFiles) {
        $relPath = $sf.FullName.Substring($stageDir.Length).TrimStart('\', '/').Replace('\', '/')
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
            $zipArchive,
            $sf.FullName,
            $relPath,
            [System.IO.Compression.CompressionLevel]::Optimal
        ) | Out-Null
    }
} finally {
    $zipArchive.Dispose()
    if (Test-Path $stageDir) {
        Remove-Item -Path $stageDir -Recurse -Force
    }
}

$sizeKb = [Math]::Round(((Get-Item $destZip).Length / 1KB), 2)
Write-Host "PASS: Created Linux-compatible Paper 2.1 Colab bundle ($sizeKb KB): $destZip" -ForegroundColor Green
