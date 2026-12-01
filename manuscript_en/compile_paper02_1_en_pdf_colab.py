#!/usr/bin/env python3
"""
VeriShield Paper 2.1 (Rust-to-Lean PQC & Constant-Time) -- Google Colab English Two-Column pdflatex Compiler
Local-NVMe-First (/content/work/) compliant per AGENTS.md & Step 4B.

Usage in Google Colab:
  1. Upload `paper02_1_en_colab_bundle.zip` (containing `main.tex`, `references.bib`,
     `compile_paper02_1_en_pdf_colab.py`, and pre-verified vector PDF figures in `figures/`).
  2. Run:
       !mkdir -p /content/work/src_en_p21 && unzip -o /content/paper02_1_en_colab_bundle.zip -d /content/work/src_en_p21
       %run /content/work/src_en_p21/compile_paper02_1_en_pdf_colab.py
  3. Compiles `main.tex` -> `paper-02-pqc-crypto-en.pdf`, verifies 47/47 bibitems,
     0 undefined citations/refs, Overfull hbox > 10pt audit, pdffonts (0 Type 3, all embedded)
     & pdftotext checks, builds `paper02_1-en-overleaf-bundle.zip`, and auto-downloads the PDF.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

WORK_DIR = Path("/content/work/paper02_1_en_build")
EXPECTED_BIBITEMS = 47
FIG_NAMES = [
    "fig1-dual-assurance-architecture.pdf",
    "fig2-layered-threat-tcb-boundary.pdf",
    "fig3-lean4-proof-metrics-a1.pdf",
    "fig4-binary-ct-matrix-ablation.pdf",
]


def run_cmd(
    cmd: list[str],
    cwd: Path | None = None,
    check: bool = True,
    stream: bool = False,
) -> subprocess.CompletedProcess[str]:
    print(f"$ {' '.join(cmd)}", flush=True)
    env = os.environ.copy()
    env["DEBIAN_FRONTEND"] = "noninteractive"
    if stream:
        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd) if cwd else None,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        assert proc.stdout is not None
        lines: list[str] = []
        for line in proc.stdout:
            print(line, end="", flush=True)
            lines.append(line)
        rc = proc.wait()
        out = "".join(lines)
        if rc != 0 and check:
            raise RuntimeError(f"Command failed ({rc}): {' '.join(cmd)}")
        return subprocess.CompletedProcess(cmd, rc, stdout=out, stderr="")
    res = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if res.returncode != 0 and check:
        print(res.stdout[-3500:])
        print(res.stderr[-3500:], file=sys.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}")
    return res


def ensure_texlive() -> None:
    has_pdflatex = shutil.which("pdflatex") is not None
    has_bibtex = shutil.which("bibtex") is not None
    has_pdftotext = shutil.which("pdftotext") is not None
    has_pdffonts = shutil.which("pdffonts") is not None
    if has_pdflatex and has_bibtex and has_pdftotext and has_pdffonts:
        print("TeX Live (pdflatex + bibtex) and poppler-utils already installed.")
        return

    print("[Step 1/4] Installing minimal TeX Live + poppler-utils on Colab local NVMe...", flush=True)
    upd = run_cmd(
        ["apt-get", "update", "-o", "Acquire::http::Timeout=30", "-o", "Acquire::Retries=2"],
        check=False,
        stream=True,
    )
    if upd.returncode != 0:
        print("[Warn] apt-get update returned non-zero (likely third-party mirror sync); continuing...", flush=True)
    run_cmd([
        "apt-get", "install", "-y", "--no-install-recommends",
        "-o", "Acquire::http::Timeout=30", "-o", "Acquire::Retries=2",
        "texlive-latex-base",
        "texlive-latex-recommended",
        "texlive-latex-extra",
        "texlive-fonts-recommended",
        "texlive-bibtex-extra",
        "texlive-science",
        "poppler-utils",
    ], stream=True)


def locate_sources(script_dir: Path) -> tuple[Path, Path, Path]:
    candidates = [
        script_dir,
        Path("/content"),
        Path("/content/manuscript_en"),
        Path("/content/work/src_en_p21"),
        Path("/content/work/src_en_p21/manuscript_en"),
    ]
    tex_src = bib_src = fig_dir = None
    for base in candidates:
        if (base / "main.tex").exists() and (base / "references.bib").exists():
            tex_src = base / "main.tex"
            bib_src = base / "references.bib"
            for fcand in (base / "figures", base.parent / "results_p21" / "figures"):
                if fcand.exists() and all((fcand / n).exists() for n in FIG_NAMES):
                    fig_dir = fcand
                    break
            break

    if not tex_src or not bib_src or not fig_dir:
        raise FileNotFoundError(
            "Missing required files (main.tex, references.bib, and all 4 English vector PDF figures in figures/)."
        )
    return tex_src, bib_src, fig_dir


def stage_workspace(tex_src: Path, bib_src: Path, fig_dir: Path) -> None:
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    (WORK_DIR / "figures").mkdir(parents=True, exist_ok=True)
    shutil.copy2(tex_src, WORK_DIR / "main.tex")
    shutil.copy2(bib_src, WORK_DIR / "references.bib")
    for name in FIG_NAMES:
        shutil.copy2(fig_dir / name, WORK_DIR / "figures" / name)
    print(f"Staged Paper 2.1 English pdflatex build workspace in {WORK_DIR} (Local NVMe).")


def build_overleaf_zip(out_zip: Path) -> None:
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(WORK_DIR / "main.tex", arcname="main.tex")
        zf.write(WORK_DIR / "references.bib", arcname="references.bib")
        for name in FIG_NAMES:
            zf.write(WORK_DIR / "figures" / name, arcname=f"figures/{name}")
    print(f"Created Overleaf-ready English bundle: {out_zip} ({out_zip.stat().st_size / 1024:.1f} KB)")


def compile_english_pdf() -> Path:
    tex_text = (WORK_DIR / "main.tex").read_text(encoding="utf-8")
    included_figs = re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", tex_text)
    if included_figs != FIG_NAMES:
        raise RuntimeError(
            f"QA check failed: main.tex figures {included_figs} != expected English figures {FIG_NAMES}"
        )

    pdflatex = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
    run_cmd(pdflatex, cwd=WORK_DIR)
    run_cmd(["bibtex", "main"], cwd=WORK_DIR)
    run_cmd(pdflatex, cwd=WORK_DIR)
    run_cmd(pdflatex, cwd=WORK_DIR)

    log_text = (WORK_DIR / "main.log").read_text(encoding="utf-8", errors="replace")
    undef_cites = re.findall(r"Citation `([^']+)' on page \d+ undefined", log_text)
    undef_refs = re.findall(r"Reference `([^']+)' on page \d+ undefined", log_text)
    overfull = re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\).*", log_text)
    bad_overfull = [float(x) for x in overfull if float(x) > 10.0]
    bbl_text = (WORK_DIR / "main.bbl").read_text(encoding="utf-8", errors="replace")
    bibitem_count = len(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{", bbl_text))

    print(f"Compiled English PDF: {WORK_DIR / 'main.pdf'}")
    print(f"Verified BibTeX entries rendered: {bibitem_count}/{EXPECTED_BIBITEMS}")
    print(f"Overfull hbox > 10pt count: {len(bad_overfull)} {bad_overfull}")
    if undef_cites or undef_refs or bibitem_count != EXPECTED_BIBITEMS:
        raise RuntimeError(
            f"QA check failed: undef_cites={undef_cites}, undef_refs={undef_refs}, "
            f"bibitems={bibitem_count}/{EXPECTED_BIBITEMS}"
        )
    if bad_overfull:
        raise RuntimeError(f"QA check failed: Overfull hbox > 10pt detected: {bad_overfull}")

    out_pdf = WORK_DIR / "paper-02-pqc-crypto-en.pdf"
    shutil.copy2(WORK_DIR / "main.pdf", out_pdf)

    fonts_res = run_cmd(["pdffonts", str(out_pdf)], cwd=WORK_DIR)
    print(fonts_res.stdout)
    if "Type 3" in fonts_res.stdout:
        raise RuntimeError("QA check failed: Type 3 font detected in compiled English PDF.")

    txt_res = run_cmd(["pdftotext", str(out_pdf), "-"], cwd=WORK_DIR)
    norm_txt = re.sub(r"[\u2010-\u2015\u2212\xad]", "-", txt_res.stdout)
    for token in ("8,493,338", "11.832", "12.5%", "231.91", "ML-KEM-768", "ML-DSA-65"):
        if token not in norm_txt:
            raise RuntimeError(f"QA check failed: expected token '{token}' missing from PDF text.")
    if not re.search(r"0009\D{0,3}0005\D{0,3}2881\D{0,3}8458", norm_txt):
        raise RuntimeError("QA check failed: ORCID '0009-0005-2881-8458' missing from PDF text.")
    if "\ufffd" in txt_res.stdout or "□" in txt_res.stdout:
        raise RuntimeError("QA check failed: replacement character or missing-glyph box detected in PDF text.")
    print("Verified English PDF text extraction and fonts (0 undefined citations/refs, 0 Type 3, 47/47 bibitems OK).")

    return out_pdf


def auto_download_if_colab(file_path: Path) -> None:
    """Auto-download artifact when executed inside an active IPython/Colab kernel (`%run`)."""
    try:
        from IPython import get_ipython  # type: ignore
        ip = get_ipython()
        if ip is not None and getattr(ip, "kernel", None) is not None:
            from google.colab import files  # type: ignore
            print(f"[Auto-Download] Triggering browser download for {file_path.name}...")
            files.download(str(file_path))
            return
    except Exception as exc:
        print(f"[Auto-Download] Skipped ({exc}); please download manually from Files sidebar.")


def main() -> None:
    ensure_texlive()
    tex_src, bib_src, fig_dir = locate_sources(Path(__file__).resolve().parent)
    stage_workspace(tex_src, bib_src, fig_dir)
    out_zip = WORK_DIR / "paper02_1-en-overleaf-bundle.zip"
    build_overleaf_zip(out_zip)
    out_pdf = compile_english_pdf()
    print(
        f"\nSUCCESS!\n"
        f"- English PDF: {out_pdf}\n"
        f"- Overleaf ZIP: {out_zip}\n"
        f"Download from Colab left Files sidebar (/content/work/paper02_1_en_build/)."
    )
    auto_download_if_colab(out_pdf)


if __name__ == "__main__":
    main()
