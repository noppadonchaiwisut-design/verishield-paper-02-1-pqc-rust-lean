#!/usr/bin/env python3
"""plot_paper02_1_figures.py — Publication-Grade 300 DPI Figure Generator for Paper 2.1.

STRICT INTEGRITY RULE (@03-formal-lab-engineer):
  - Architecture figures (`fig1`, `fig2`) follow `[DIAGRAM SPEC: แผนภาพที่ 1 & 2]` in Paper 2.1.
  - Empirical figures (`fig3`, `fig4`) read ONLY real `summary_metrics_p21.json` produced on
    Google Colab (`/content/work/paper02_1_pqc_rust/results/summary_metrics_p21.json` using
    `encoding="utf-8-sig"`). NEVER plots placeholder or fabricated numbers.
  - Enforces `DPI = 300`, `DejaVu Sans`, English labels (`2200+ px` wide), `ylim(0, 128)` with
    `loc="upper center", ncol=3` on 100% bar charts, and explicit `fig.subplots_adjust(...)`.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

DPI = 300
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.edgecolor": "#cbd5e1",
        "axes.linewidth": 0.9,
        "savefig.facecolor": "white",
    }
)


def _save_all(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.png", dpi=DPI, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(out_dir / f"{stem}.svg", bbox_inches="tight", pad_inches=0.18)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)


def _box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str,
    fc: str,
    ec: str,
    title_color: str = "#0f172a",
    title_fontsize: float = 8.6,
) -> None:
    b = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.35,rounding_size=1.1",
        facecolor=fc,
        edgecolor=ec,
        linewidth=1.35,
    )
    ax.add_patch(b)
    ax.text(
        x + w / 2,
        y + h - 2.3,
        title,
        ha="center",
        va="top",
        fontsize=title_fontsize,
        fontweight="bold",
        color=title_color,
    )
    ax.text(
        x + w / 2,
        y + h / 2 - 1.5,
        body,
        ha="center",
        va="center",
        fontsize=7.5,
        color="#334155",
    )


def _arrow(ax: plt.Axes, x0: float, y0: float, x1: float, y1: float, color: str = "#475569") -> None:
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.65", lw=1.45, color=color),
    )


def draw_fig1_dual_assurance_architecture(out_dir: Path) -> None:
    """Diagram Spec 1: Dual-Assurance Rust-to-Lean 4 & Binary-CT Pipeline with TCB Boundaries."""
    fig, ax = plt.subplots(figsize=(13.6, 8.0))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        97.8,
        "Figure 1: Dual-Assurance Rust-to-Lean 4 and Binary Constant-Time Verification Architecture",
        ha="center",
        va="top",
        fontsize=12.2,
        fontweight="bold",
        color="#0f172a",
    )

    _box(
        ax,
        3.5,
        82.0,
        52.5,
        11.0,
        "Single Source of Truth: Safe Rust Core (#![no_std], #![forbid(unsafe_code)])",
        "ML-KEM-768 & ML-DSA-65 Algebraic Core  |  Division-Free Compress & Decompose\n"
        "Fixed-Width Integers (i16/i32/i64/u64) + black_box Optimization Barriers",
        "#eff6ff",
        "#2563eb",
        title_fontsize=8.0,
    )
    _box(
        ax,
        61.0,
        82.0,
        34.5,
        11.0,
        "NIST FIPS 203 & FIPS 204 Standards",
        "Executable Specs & ACVP KAT Vectors\nDifferential Cross-Check (Rust <-> Lean 4)",
        "#f0fdf4",
        "#16a34a",
    )
    _arrow(ax, 61.0, 87.5, 56.4, 87.5, "#16a34a")

    tcb_left = patches.FancyBboxPatch(
        (3.0, 20.4),
        44.5,
        56.1,
        boxstyle="round,pad=0.4,rounding_size=1.4",
        facecolor="#f8fafc",
        edgecolor="#2563eb",
        linestyle="--",
        linewidth=1.5,
    )
    ax.add_patch(tcb_left)
    ax.text(
        25.25,
        21.3,
        "PATH A: FUNCTIONAL & BOUNDS ASSURANCE  [TCB: Functional]",
        ha="center",
        va="bottom",
        fontsize=8.1,
        fontweight="bold",
        color="#1d4ed8",
    )

    _box(
        ax,
        5.5,
        63.0,
        39.5,
        10.5,
        "Charon / Safe-Rust MIR -> Pure Lean 4 Extractor",
        "Translates Borrow-Checked Safe Rust into Pure Result Monad\n"
        "Explicitly Wraps Integer Overflow & Array Bounds in Result.ok",
        "#ffffff",
        "#3b82f6",
    )
    _box(
        ax,
        5.5,
        46.5,
        24.5,
        12.5,
        "Lean 4 Formal Proofs",
        "Montgomery / Barrett / reduce32\n7 & 8-Layer NTT Bounds\nDivision-Free Compress/Decompose",
        "#ffffff",
        "#3b82f6",
    )
    _box(
        ax,
        31.8,
        46.5,
        14.5,
        12.5,
        "Untrusted Tactics",
        "omega / ring\nbv_decide (A1)\n(Out of TCB)",
        "#fff7ed",
        "#f97316",
        "#9a3412",
    )
    _arrow(ax, 31.8, 52.8, 30.2, 52.8, "#f97316")

    _box(
        ax,
        5.5,
        25.5,
        39.5,
        15.5,
        "Lean 4 Kernel & Strict Axiom Gate (0 sorry)",
        "Small Trusted CIC Kernel + External Fresh Replay (leanchecker)\n"
        "Kernel-Pure Gate: #print axioms subseteq {propext, choice, Quot.sound}\n"
        "100% NIST FIPS 203 / 204 KAT & Exhaustive Z_q Equivalence",
        "#dbeafe",
        "#1d4ed8",
    )

    _arrow(ax, 25.5, 82.0, 25.5, 73.8, "#2563eb")
    _arrow(ax, 20.0, 63.0, 20.0, 59.3, "#2563eb")
    _arrow(ax, 20.0, 46.5, 20.0, 41.3, "#2563eb")

    _box(
        ax,
        52.5,
        62.5,
        43.5,
        13.5,
        "rustc / LLVM Multi-Flag Compiler  [EXCLUDED FROM CT-TCB]",
        "Compiles Single Rust Source across -O0, -O2, -O3, -Os, -Oz\n"
        "Emits x86-64 ELF Object Code (.o) & LLVM IR (.ll)",
        "#fffbeb",
        "#d97706",
        "#92400e",
    )

    tcb_right = patches.FancyBboxPatch(
        (51.5, 20.4),
        45.5,
        38.1,
        boxstyle="round,pad=0.4,rounding_size=1.4",
        facecolor="#fdf2f8",
        edgecolor="#be185d",
        linestyle="--",
        linewidth=1.5,
    )
    ax.add_patch(tcb_right)
    ax.text(
        74.25,
        21.3,
        "PATH B: BINARY CONSTANT-TIME GATE  [TCB: Constant-Time]",
        ha="center",
        va="bottom",
        fontsize=8.1,
        fontweight="bold",
        color="#9d174d",
    )

    _box(
        ax,
        53.5,
        43.0,
        20.2,
        13.0,
        "Variable-Latency Scanner",
        "objdump -dr Disassembly\nZero div / idiv / __udiv*\nBlocks KyberSlash & CVE",
        "#ffffff",
        "#db2777",
    )
    _box(
        ax,
        75.2,
        43.0,
        20.2,
        13.0,
        "Relational Binary Taint",
        "RelBinCT / Binsec-Style\n0 Secret Branches (jcc)\n0 Secret Cache Indexing",
        "#ffffff",
        "#db2777",
    )
    _box(
        ax,
        53.5,
        25.5,
        41.9,
        13.5,
        "Positive-Control & Isolated-Secret dudect Smoke Gate",
        "Mandatory Catch on PC-KS1/KS2, PC-DSA-DIV, PC-BRANCH (0% Silent FN)\n"
        "CT-KAT Isolated-Secret Welch's |t| Screening across All 5 Flags",
        "#fce7f3",
        "#be185d",
    )

    _arrow(ax, 45.0, 82.0, 68.0, 76.3, "#d97706")
    _arrow(ax, 64.0, 62.5, 63.6, 56.3, "#be185d")
    _arrow(ax, 84.0, 62.5, 85.0, 56.3, "#be185d")
    _arrow(ax, 63.6, 43.0, 68.0, 39.3, "#be185d")
    _arrow(ax, 85.0, 43.0, 80.0, 39.3, "#be185d")

    _box(
        ax,
        18.0,
        4.5,
        64.0,
        11.5,
        "Dual-Assurance Release Gate  (Verified ML-KEM & ML-DSA Artifact + RO-Crate 1.1)",
        "Accepts Artifact ONLY when Path A (0 sorry, T_0 Axioms, 100% KATs) AND Path B (100% Multi-Flag Binary CT) PASS",
        "#ecfdf5",
        "#059669",
        "#065f46",
    )
    _arrow(ax, 25.5, 20.0, 38.0, 16.3, "#059669")
    _arrow(ax, 74.4, 20.0, 62.0, 16.3, "#059669")

    _save_all(fig, out_dir, "fig1-dual-assurance-architecture")


def draw_fig2_layered_threat_boundary(out_dir: Path) -> None:
    """Diagram Spec 2: Five-Layer Threat Model & Software Verification Boundary."""
    fig, ax = plt.subplots(figsize=(13.6, 7.6))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        97.5,
        "Figure 2: Five-Layer Threat Model, Compiler Drift Mitigation, and Software TCB Boundary",
        ha="center",
        va="top",
        fontsize=12.2,
        fontweight="bold",
        color="#0f172a",
    )

    layers = [
        (
            79.0,
            "Layer 1: Standards & Mathematical Specs  (NIST FIPS 203 ML-KEM / FIPS 204 ML-DSA)",
            "Threat: Spec Misinterpretation, Domain Restriction (d <= 1), Missing Norm/Hint Checks",
            "Defense: Executable Lean 4 Spec + 100% ACVP KATs + Exhaustive 8.38M Z_q Check",
            "#eff6ff",
            "#2563eb",
        ),
        (
            62.5,
            "Layer 2: Portable Safe Rust Source  (#![no_std], #![forbid(unsafe_code)])",
            "Threat: Buffer Overflows, i16/i32 NTT Overflow, Panic Paths, Malformed Ciphertexts",
            "Defense: Rust Borrow Checker + Functional Result Extraction + Lean 4 (0 sorry)",
            "#f0fdf4",
            "#16a34a",
        ),
        (
            46.0,
            "Layer 3: Optimizing Compiler  (rustc / LLVM -O0, -O2, -O3, -Os, -Oz)  [OUT OF CT-TCB]",
            "Threat: KyberSlash div/idiv Injection (-Os), CVE-2026-22705 UDIV, cmov-to-jne Reversion",
            "Defense: Division-Free Barrett Multipliers + black_box Barriers + Post-Compile Audit",
            "#fff7ed",
            "#ea580c",
        ),
        (
            29.5,
            "Layer 4: Compiled Machine Binary  (x86-64 ELF Object & Disassembly)",
            "Threat: Secret-Dependent Branches, Secret Cache Indexing, Variable-Latency Instructions",
            "Defense: objdump Zero-Div Gate + RelBinCT Symbolic Taint + Isolated-Secret dudect",
            "#fdf2f8",
            "#db2777",
        ),
    ]

    for y, title, threat, defense, fc, ec in layers:
        b = patches.FancyBboxPatch(
            (4.0, y),
            92.0,
            13.2,
            boxstyle="round,pad=0.35,rounding_size=1.1",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.4,
        )
        ax.add_patch(b)
        ax.text(5.8, y + 10.7, title, fontsize=8.9, fontweight="bold", color="#0f172a")
        ax.text(5.8, y + 6.1, threat, fontsize=7.8, color="#991b1b")
        ax.text(5.8, y + 2.3, defense, fontsize=7.8, fontweight="bold", color="#1e3a8a")

    ax.plot([3.0, 97.0], [24.2, 24.2], linestyle="--", linewidth=2.2, color="#dc2626")
    ax.text(
        50,
        25.1,
        "SOFTWARE VERIFICATION BOUNDARY  (End of Formal & Binary CT Guarantees / End of TCB)",
        ha="center",
        va="bottom",
        fontsize=8.5,
        fontweight="bold",
        color="#dc2626",
    )

    b5 = patches.FancyBboxPatch(
        (4.0, 5.5),
        92.0,
        15.5,
        boxstyle="round,pad=0.35,rounding_size=1.1",
        facecolor="#f1f5f9",
        edgecolor="#64748b",
        linewidth=1.4,
    )
    ax.add_patch(b5)
    ax.text(
        5.8,
        18.2,
        "Layer 5: CPU Microarchitecture & Physical Silicon  [Explicitly Out-of-Scope Residual Risks]",
        fontsize=8.9,
        fontweight="bold",
        color="#334155",
    )
    ax.text(
        5.8,
        12.4,
        "Residual Threats: Data Memory-Dependent Prefetchers (GoFetch)  |  Transient Execution (Spectre v1/RSB)\n"
        "Physical NTT Twiddle Fault Injection (Rank 254/255)  |  Power/EM Side-Channels & Dynamic Frequency Scaling",
        fontsize=7.7,
        color="#475569",
    )
    ax.text(
        5.8,
        7.3,
        "Hardware Mitigations Required in Deployment: ARM DIT / x86 DOIT Bits, SLH, Masked Hardware & Redundant NTT",
        fontsize=7.6,
        fontweight="bold",
        color="#0f172a",
    )

    _save_all(fig, out_dir, "fig2-layered-threat-tcb-boundary")


def draw_fig3_lean4_proof_metrics(summary: dict[str, Any], out_dir: Path) -> None:
    """Empirical Figure 3: Table 4.1 Lean 4 LOC, Verification Wall Time & Ablation A1."""
    t41 = summary["table4_1_lean_and_kats"]
    t43 = summary["table4_3_ablation"]
    mods = t41["modules"]

    short_labels = [
        "M1: KEM\nReduce",
        "M2: KEM\n7L-NTT",
        "M3: KEM\nCompress",
        "M4: KEM-768\nCore",
        "M5: DSA\nReduce32",
        "M6: DSA\n8L-NTT",
        "M7: DSA\nDecompose",
        "M8: DSA-65\nCore",
    ]
    rust_locs = [int(m["rust_loc"]) for m in mods]
    proof_locs = [int(m["proof_loc"]) for m in mods]
    verify_secs = [float(m["verify_sec"]) for m in mods]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.8), gridspec_kw={"width_ratios": [1.22, 1.08]})
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "Figure 3: Lean 4 Proof Effort vs. Safe Rust LOC and Kernel Verification Time (0 sorry Across All 8 Modules)",
        fontsize=11.6,
        fontweight="bold",
        color="#0f172a",
        y=0.97,
    )

    x = np.arange(len(short_labels))
    w = 0.36
    b1 = ax1.bar(x - w / 2, rust_locs, width=w, label="Safe Rust LOC", color="#2563eb", edgecolor="#1e40af")
    b2 = ax1.bar(x + w / 2, proof_locs, width=w, label="Lean 4 Proof LOC (0 sorry)", color="#10b981", edgecolor="#047857")

    max_y = max(max(rust_locs), max(proof_locs))
    ax1.set_ylim(0, max_y * 1.28)
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_labels, fontsize=8.0)
    ax1.set_ylabel("Lines of Code (Non-Blank, Non-Comment LOC)", fontsize=9.0, fontweight="bold")
    ax1.set_title("(a) Safe Rust Implementation vs. Lean 4 Proof LOC", fontsize=9.8, fontweight="bold", pad=8)
    ax1.legend(loc="upper center", ncol=2, frameon=True, fontsize=8.3)
    ax1.grid(axis="y", linestyle=":", alpha=0.6)

    for bars in (b1, b2):
        for bar in bars:
            hv = int(bar.get_height())
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                hv + max_y * 0.018,
                f"{hv}",
                ha="center",
                va="bottom",
                fontsize=7.3,
                fontweight="bold",
                color="#1e293b",
            )

    labels_b = [f"M{i+1}" for i in range(8)] + ["A1-Pure\n(omega)", "A1-BV\n(bv_decide)"]
    secs_b = verify_secs + [
        float(t43["A1_Pure"]["verify_sec"]),
        float(t43["A1_BV"]["verify_sec"]),
    ]
    colors_b = ["#0ea5e9"] * 8 + ["#16a34a", "#f59e0b"]
    x2 = np.arange(len(labels_b))
    bars_t = ax2.bar(x2, secs_b, width=0.58, color=colors_b, edgecolor="#334155")
    max_s = max(secs_b) if max(secs_b) > 0 else 1.0
    ax2.set_ylim(0, max_s * 1.28)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels_b, fontsize=6.9)
    ax2.set_ylabel("Lean 4 Kernel Wall Time (seconds)", fontsize=9.0, fontweight="bold")
    ax2.set_title("(b) Kernel Check Time & Ablation A1 (T0 vs. bv_decide)", fontsize=9.8, fontweight="bold", pad=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.6)

    for bar in bars_t:
        sv = float(bar.get_height())
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            sv + max_s * 0.02,
            f"{sv:.2f}s",
            ha="center",
            va="bottom",
            fontsize=7.2,
            fontweight="bold",
            color="#0f172a",
        )

    fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.14, wspace=0.22)
    _save_all(fig, out_dir, "fig3-lean4-proof-metrics-a1")


def draw_fig4_binary_ct_and_ablation(summary: dict[str, Any], out_dir: Path) -> None:
    """Empirical Figure 4: Multi-Flag Binary CT Pass / Catch Rates & Ablation A2-A4."""
    t42 = summary["table4_2_binary_ct"]
    t43 = summary["table4_3_ablation"]
    rows = t42["rows"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.8), gridspec_kw={"width_ratios": [1.25, 1.0]})
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "Figure 4: Multi-Flag (-O0 to -Oz) Binary Constant-Time Assurance, Positive Controls, and Ablation A3-A4",
        fontsize=11.5,
        fontweight="bold",
        color="#0f172a",
        y=0.97,
    )

    cat_labels = [
        "ML-KEM-768\n(Hardened)",
        "ML-DSA-65\n(Hardened)",
        "PC-KS1/KS2\n(KyberSlash)",
        "PC-DSA-DIV\n(CVE-22705)",
        "PC-BRANCH\n(Early Exit)",
        "A3: IR-Only\nCatch Rate",
        "A3: Binary\nCatch Rate",
    ]
    ir_catch_pct = round(100.0 - float(t43["A3_Layer"]["ir_fnr_pct"]), 2)
    bin_catch_pct = round(100.0 - float(t43["A3_Layer"]["binary_fnr_pct"]), 2)

    ct_pass_vals = [
        float(rows[0]["binary_ct_pass_rate_pct"]),
        float(rows[1]["binary_ct_pass_rate_pct"]),
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
    ]
    leak_catch_vals = [
        0.0,
        0.0,
        round(100.0 - float(rows[2]["binary_ct_pass_rate_pct"]), 2),
        round(100.0 - float(rows[3]["binary_ct_pass_rate_pct"]), 2),
        round(100.0 - float(rows[4]["binary_ct_pass_rate_pct"]), 2),
        ir_catch_pct,
        bin_catch_pct,
    ]

    x = np.arange(len(cat_labels))
    b_pass = ax1.bar(x[:2], ct_pass_vals[:2], width=0.55, color="#10b981", edgecolor="#047857", label="Binary CT Pass (%)")
    b_catch = ax1.bar(x[2:5], leak_catch_vals[2:5], width=0.55, color="#ef4444", edgecolor="#b91c1c", label="Vuln Caught (%)")
    b_a3 = ax1.bar(x[5:], leak_catch_vals[5:], width=0.55, color="#6366f1", edgecolor="#4338ca", label="Ablation A3 Catch (%)")

    ax1.set_ylim(0, 128)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cat_labels, fontsize=7.6)
    ax1.set_ylabel("Verification Rate (%)", fontsize=9.0, fontweight="bold")
    ax1.set_title("(a) Multi-Flag Binary CT Gate & IR-vs-Binary Catch Rate", fontsize=9.7, fontweight="bold", pad=8)
    ax1.legend(loc="upper center", ncol=3, frameon=True, fontsize=7.9)
    ax1.grid(axis="y", linestyle=":", alpha=0.6)

    for grp in (b_pass, b_catch, b_a3):
        for bar in grp:
            v = float(bar.get_height())
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                v + 2.2,
                f"{v:.1f}%",
                ha="center",
                va="bottom",
                fontsize=7.5,
                fontweight="bold",
                color="#0f172a",
            )

    t_labels = [
        "ML-KEM-768\n(Isolated Sec)",
        "ML-DSA-65\n(Isolated Sec)",
        "A4: Mixed\nPubKey (FP)",
        "PC-KS1/KS2\n(Div Leak)",
        "PC-DSA-DIV\n(Div Leak)",
        "PC-BRANCH\n(Branch Leak)",
    ]
    t_vals = [
        float(rows[0]["dudect_max_abs_t_colab_smoke"]),
        float(rows[1]["dudect_max_abs_t_colab_smoke"]),
        float(t43["A4_Input"]["mixed_pubkey_abs_t"]),
        float(rows[2]["dudect_max_abs_t_colab_smoke"]),
        float(rows[3]["dudect_max_abs_t_colab_smoke"]),
        float(rows[4]["dudect_max_abs_t_colab_smoke"]),
    ]
    t_colors = ["#10b981", "#10b981", "#f59e0b", "#ef4444", "#ef4444", "#ef4444"]
    x2 = np.arange(len(t_labels))
    bars2 = ax2.bar(x2, t_vals, width=0.56, color=t_colors, edgecolor="#334155")
    ax2.axhline(4.5, color="#dc2626", linestyle="--", linewidth=1.3, label="dudect |t| = 4.5 Threshold")
    top_t = max(max(t_vals), 6.0)
    ax2.set_ylim(0, top_t * 1.28)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(t_labels, fontsize=7.6)
    ax2.set_ylabel("Welch's |t| Statistic (Colab Smoke)", fontsize=9.0, fontweight="bold")
    ax2.set_title("(b) dudect Smoke & Ablation A4 (Mixed vs. Isolated Key)", fontsize=9.7, fontweight="bold", pad=8)
    ax2.legend(loc="upper center", ncol=1, frameon=True, fontsize=8.1)
    ax2.grid(axis="y", linestyle=":", alpha=0.6)

    for bar in bars2:
        tv = float(bar.get_height())
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            tv + top_t * 0.02,
            f"{tv:.2f}",
            ha="center",
            va="bottom",
            fontsize=7.4,
            fontweight="bold",
            color="#0f172a",
        )

    fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.14, wspace=0.22)
    _save_all(fig, out_dir, "fig4-binary-ct-matrix-ablation")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 300 DPI figures for Paper 2.1.")
    parser.add_argument(
        "--summary-json",
        default="/content/work/paper02_1_pqc_rust/results/summary_metrics_p21.json",
        help="Path to empirical `summary_metrics_p21.json`.",
    )
    parser.add_argument(
        "--out-dir",
        default="/content/work/paper02_1_pqc_rust/figures",
        help="Output directory for 300 DPI `.png`, `.svg`, and `.pdf` figures.",
    )
    parser.add_argument(
        "--diagrams-only",
        action="store_true",
        help="Render only deterministic architecture diagrams (Fig 1 & Fig 2).",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    draw_fig1_dual_assurance_architecture(out_dir)
    draw_fig2_layered_threat_boundary(out_dir)
    print(f"[300 DPI] Rendered architecture diagrams (Fig 1 & Fig 2) -> {out_dir}")

    if args.diagrams_only:
        return 0

    summary_path = Path(args.summary_json)
    if not summary_path.exists():
        raise FileNotFoundError(
            f"Empirical summary not found at {summary_path}! Run `run_p21_experiment.py` on Colab first."
        )
    summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    for req_key in ("table4_1_lean_and_kats", "table4_2_binary_ct", "table4_3_ablation"):
        if req_key not in summary:
            raise KeyError(
                f"Missing required empirical suite `{req_key}` in {summary_path}! "
                "Ensure both Cell 3 (`table4_1_lean`) and Cell 4 (`table4_2_ct`) finished with `[DONE]`."
            )
    draw_fig3_lean4_proof_metrics(summary, out_dir)
    draw_fig4_binary_ct_and_ablation(summary, out_dir)
    print(f"[300 DPI] Rendered empirical figures (Fig 3 & Fig 4) from real Colab data -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
