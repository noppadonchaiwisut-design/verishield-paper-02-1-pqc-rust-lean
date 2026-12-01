# VeriShield Paper 2.1 — Formally Verified Post-Quantum Cryptography via Rust-to-Lean 4 and Constant-Time Assurance (ML-KEM & ML-DSA)

**Author:** Noppadon Chaiwisut (นพดล ชัยวิสูตร)  
**Affiliation:** Independent Researcher, Thailand  
**ORCID:** https://orcid.org/0009-0005-2881-8458  
**License:** Creative Commons Attribution 4.0 International (`CC BY 4.0`)  
**Status:** PASS QA (Step 4A-QA & Step 4B-QA) — Ready for Public Release `v1.0.0` (`L2 HITL`)

---

## Overview

This directory contains the complete bilingual manuscripts (Step 4A Thai + Step 4B English LaTeX), BibTeX bibliography (`47/47` verified primary references), and reproducible `$0` Google Colab empirical artifacts (**RO-Crate 1.1** + `SHA256SUMS.txt` `17/17 PASS`) for **VeriShield Paper 2.1**.

### Verified Empirical Highlights (`Lean 4.36.0` + `rustc 1.100.1`, Google Colab Free Tier)
* **Gate 0 Micro-Sample ($N=5$):** `5/5 PASS` in `3.44 s`.
* **Lean 4 Kernel & `leanchecker` Audit (8/8 Modules):** `553` Safe Rust LOC, `168` generated Lean LOC, `366` proof LOC (overall ratio `0.66`), `11.832 s` total verification wall time, `0.526 GB` peak RAM, `0 sorry`, 100% $\mathcal{T}_0$ (`propext`, `Classical.choice`, `Quot.sound`), unified `leanchecker --fresh Proof_Umbrella_All8` PASS across all 8 modules, and `12/12` Rust-to-Lean differential cross-checks.
* **NIST ACVP KATs & Exhaustive $\mathbb{Z}_q$ Equivalence:** `8,493,338 / 8,493,338 (100.0%)` passed across all 8 modules.
* **Multi-Flag Binary Constant-Time Gate (`-O0`, `-O2`, `-O3`, `-Os`, `-Oz` via `RelBinCT_x86_64+objdump`):**
  * Hardened `ML-KEM-768` & `ML-DSA-65`: `100.0% (5/5 flags each)` PASS (`0` div instructions, `0` secret branches, `0` secret-indexed memory accesses; isolated-secret `dudect` smoke $|t| = 0.87$ and $0.85$).
  * Injected Positive Controls (`PC-KS1/KS2`, `PC-DSA-DIV`, `PC-BRANCH`): `100.0% (6/6 builds)` CAUGHT.
* **Ablations A1–A4:**
  * `A1`: Kernel-Pure (`omega`: `30` LOC, `0.894 s`, `0.480 GB`, $\mathcal{T}_0$) vs. `bv_decide` (`20` LOC, `3.055 s`, `0.763 GB`, emits `a1_bv_caddq_16._native.bv_decide.ax_1_5` via `Lean.ofReduceBool`/`Lean.trustCompiler`).
  * `A2`: Unbarriered selection (`6` secret branch alerts) vs. `black_box` barriers (`0` alerts).
  * `A3`: LLVM-IR only (`6/8` caught, `25.0%` FNR) vs. Binary CT Gate (`7/8` caught, `12.5%` FNR — residual `1/8` adversarial build transparently disclosed).
  * `A4`: Mixed embedded public key (`|t| = 231.91`) vs. Secret-Only isolation (`|t| = 0.87`).

---

## Directory Structure

| Path | Description |
| :--- | :--- |
| `paper-02-pqc-crypto.md` | Step 4A complete Thai Markdown manuscript (47 verified primary references) |
| `manuscript_th/main_th.tex` | Step 4A 1-column Thai `XeLaTeX` source (`Garuda` + `HarfBuzz`, `figures_th/`) |
| `manuscript_th/references.bib` | Canonical UTF-8 BibTeX (`[1]`–`[47]`) |
| `manuscript_th/plot_paper02_1_figures_th.py` | Thai 300 DPI figure generator (`ภาพที่ 1..4` into `figures_th/` from real `summary_metrics_p21.json`) |
| `manuscript_th/compile_paper02_1_th_pdf_colab.py` | Local-NVMe Colab `XeLaTeX` compiler + `pdffonts`/`pdftotext` verifier (`paper-02-pqc-crypto-th.pdf`) |
| `manuscript_th/pack_paper02_1_th_colab_bundle.ps1` | PowerShell 5.1 POSIX-slash ZIP packer (`paper02_1_th_colab_bundle.zip`) |
| `paper-02-pqc-crypto-en.md` | Step 4B full publication-ready English Markdown manuscript (47 verified primary references) |
| `manuscript_en/main.tex` | Step 4B 2-column English `pdflatex` source (`tabularx`, vector PDF `figures/`) |
| `manuscript_en/references.bib` | Canonical ASCII/LaTeX-escaped BibTeX (`[1]`–`[47]`) |
| `manuscript_en/compile_paper02_1_en_pdf_colab.py` | Local-NVMe Colab `pdflatex` compiler + Overfull/font/text verifier (`paper-02-pqc-crypto-en.pdf`) |
| `manuscript_en/pack_paper02_1_en_colab_bundle.ps1` | PowerShell 5.1 POSIX-slash ZIP packer (`paper02_1_en_colab_bundle.zip`) |
| `results_p21/results/summary_metrics_p21.json` | Canonical empirical metrics JSON (`SHA-256: 35da0566...`) — *read-only lab output* |
| `results_p21/checkpoints/` | Gate 0, Table 4.1 (`table4_1_lean_modules.jsonl`), Table 4.2 (`table4_2_binary_ct.jsonl`) |
| `results_p21/figures/` | 4 publication-grade 300 DPI English figures (`fig1`–`fig4` in `.pdf`, `.png`, `.svg`) |
| `results_p21/ro-crate-metadata.json` & `SHA256SUMS.txt` | RO-Crate 1.1 metadata and `17/17` SHA-256 checksums |
| `CITATION.cff` & `LICENSE` | Citation metadata (`CC-BY-4.0`) and full license text |

---

## Claim-to-Artifact Traceability (`Cx` → `Ex`)

| Claim ID | Paper Claim & Location | Experiment / Evidence ID | Primary Artifact Path & Key | Observed Metric / Verification |
| :--- | :--- | :--- | :--- | :--- |
| **C1** | Gate 0 micro-sample readiness (`Sec. 4.1`) | **E1** (Gate 0 $N=5$) | `results_p21/checkpoints/gate0_n5_receipt_p21.json` (`gate0_passed`) | `5/5 PASS` in `3.44 s` (`SHA-256: 7431d9c1...`) |
| **C2** | 0-`sorry`, $\mathcal{T}_0$-pure Lean 4 proofs & KATs across 8 modules (`Lemmas 1–4`, `Table 4.1`, `Fig. 3`) | **E2** (Lean 4.36.0 + `leanchecker` + ACVP KATs) | `results_p21/checkpoints/table4_1_lean_modules.jsonl` (`m1_kem_reduce`..`m8_dsa_core65`) | `8/8` PASS (`553` Rust / `366` Proof LOC, `11.832 s`, `0.526 GB`, `8,493,338/8,493,338` KATs, `12/12` diff; `SHA-256: e50899a0...`) |
| **C3** | Multi-flag (`-O0`..`-Oz`) x86-64 binary CT & positive-control catch (`Table 4.2`, `Fig. 4`) | **E3** (`RelBinCT_x86_64+objdump` + `dudect` smoke) | `results_p21/checkpoints/table4_2_binary_ct.jsonl` (16 flag-target records) | `100.0%` (`5/5` flags each) for ML-KEM-768 & ML-DSA-65; `100.0%` (`6/6`) PosCtrl caught in `1.81 s` (`SHA-256: 20035565...`) |
| **C4** | Ablations A1–A4 (`omega` vs `bv_decide`, `black_box`, IR vs Binary FNR, `dudect` isolation; `Table 4.3`, `Figs. 3–4`) | **E4** (Ablation Suite A1–A4) | `results_p21/results/summary_metrics_p21.json` (`table4_3_ablation`) | A1: `0.894 s` vs `3.055 s`; A2: `6` vs `0` br; A3: `25.0%` (`6/8`) vs `12.5%` (`7/8`) FNR; A4: `\|t\|=231.91 -> 0.87` (`SHA-256: 35da0566...`) |
| **C5** | Reproducible 300 DPI figures & cryptographic package integrity (`Table 4.4`, `Figs. 1–4`) | **E5** (RO-Crate 1.1 & SHA-256 Audit) | `results_p21/SHA256SUMS.txt` & `results_p21/ro-crate-metadata.json` | `17/17` files verified (`12` figure files + `5` data/metadata files) |

### Estimated Runtime, Memory, and Disk Footprint (Google Colab Free Tier, `$0`)

* **Compute & RAM:** Standard 2-vCPU x86-64 Linux runtime (no GPU required); measured peak RAM **`0.526 GB`** (8-module Lean 4 proof check) and **`0.763 GB`** (full suite including `bv_decide` A1-BV and binary CT matrix).
* **Wall-Clock Time:** ~**`3–5 min`** cold toolchain setup (`elan`/`Lean 4.36.0` + `rustc 1.100.1`), followed by **`< 25 s`** total verification and evaluation runtime (`3.44 s` Gate 0 + `11.832 s` Lean 4 & `leanchecker` + `1.81 s` binary CT matrix + `~6.5 s` Ablations A1–A4).
* **Disk Space:** ~**`2.0 GB`** temporary Local-NVMe (`/content/work/`) for Lean 4 + Rust toolchains; **`< 15 MB`** for the packaged RO-Crate 1.1 output artifacts (`results_p21/`).

---

## Compilation Instructions (Google Colab Free Tier / Local TeX Live)

### Step 4A (Thai — `XeLaTeX` + `figures_th/`)
1. On Windows (PowerShell 5.1): run `manuscript_th/pack_paper02_1_th_colab_bundle.ps1` to build `paper02_1_th_colab_bundle.zip`.
2. On Google Colab: upload `paper02_1_th_colab_bundle.zip` and execute:
```bash
!mkdir -p /content/work/src_th_p21 && unzip -o /content/paper02_1_th_colab_bundle.zip -d /content/work/src_th_p21
%run /content/work/src_th_p21/compile_paper02_1_th_pdf_colab.py
```
*(Or locally with TeX Live + `fonts-thai-tlwg` + `fonts-dejavu-core`: `python3 plot_paper02_1_figures_th.py --summary-json ../results_p21/results/summary_metrics_p21.json --out-dir figures_th && xelatex main_th.tex && bibtex main_th && xelatex main_th.tex && xelatex main_th.tex`)*

### Step 4B (English — 2-Column `pdflatex` + Vector PDF `figures/`)
1. On Windows (PowerShell 5.1): run `manuscript_en/pack_paper02_1_en_colab_bundle.ps1` to build `paper02_1_en_colab_bundle.zip`.
2. On Google Colab: upload `paper02_1_en_colab_bundle.zip` and execute:
```bash
!mkdir -p /content/work/src_en_p21 && unzip -o /content/paper02_1_en_colab_bundle.zip -d /content/work/src_en_p21
%run /content/work/src_en_p21/compile_paper02_1_en_pdf_colab.py
```
*(Or locally with TeX Live: `cd manuscript_en && pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex`)*
