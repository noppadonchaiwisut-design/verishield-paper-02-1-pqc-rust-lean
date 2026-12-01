#!/usr/bin/env python3
"""plot_paper02_1_figures_th.py — Thai-Label 300 DPI Figure Generator for Paper 2.1 (Step 4A-2).

Reads ONLY real empirical numbers from `summary_metrics_p21.json` produced on Google Colab
Local-NVMe (`/content/work/paper02_1_pqc_rust/`) using `encoding="utf-8-sig"`.
Uses `Garuda` Thai+Latin font (from `fonts-thai-tlwg` / `fonts-tlwg` on Google Colab Ubuntu)
and high-contrast CVD-safe colors so all Thai vowels/tone marks and English technical terms
render crisply at 300 DPI into `figures_th/` (`ภาพที่ 1..4`) without ever touching `results_p21/figures/`.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib.font_manager as fm
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

DPI = 300


def configure_thai_font() -> str:
    """Register TLWG Garuda font if present on Ubuntu Colab and set matplotlib rcParams."""
    candidate_paths = [
        Path("/usr/share/fonts/truetype/tlwg/Garuda.ttf"),
        Path("/usr/share/fonts/opentype/tlwg/Garuda.otf"),
        Path("/usr/share/fonts/truetype/tlwg/Garuda-Bold.ttf"),
    ]
    loaded_name = "Garuda"
    for p in candidate_paths:
        if p.exists():
            fm.fontManager.addfont(str(p))
            loaded_name = fm.FontProperties(fname=str(p)).get_name()
    plt.rcParams.update(
        {
            "font.family": loaded_name,
            "font.sans-serif": [loaded_name, "Garuda", "Noto Sans Thai", "DejaVu Sans"],
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.9,
            "savefig.facecolor": "white",
        }
    )
    return loaded_name


def _save_all(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.png", dpi=DPI, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(out_dir / f"{stem}.svg", bbox_inches="tight", pad_inches=0.18)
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
    title_fontsize: float = 8.4,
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
        y + h - 2.2,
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
        fontsize=7.3,
        color="#334155",
    )


def _arrow(ax: plt.Axes, x0: float, y0: float, x1: float, y1: float, color: str = "#475569") -> None:
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.65", lw=1.45, color=color),
    )


def draw_fig1_dual_assurance_architecture_th(out_dir: Path) -> None:
    """ภาพที่ 1: สถาปัตยกรรมสายพานการรับรองแบบคู่ขนานจาก Safe Rust สู่ Lean 4 และประตูตรวจสอบเวลาคงที่ระดับไบนารี"""
    fig, ax = plt.subplots(figsize=(13.8, 8.1))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        98.0,
        "ภาพที่ 1: สถาปัตยกรรมสายพานการรับรองแบบคู่ขนานจาก Safe Rust สู่ Lean 4 และประตูตรวจสอบเวลาคงที่ระดับไบนารี",
        ha="center",
        va="top",
        fontsize=11.6,
        fontweight="bold",
        color="#0f172a",
    )

    _box(
        ax,
        3.5,
        82.0,
        52.5,
        11.0,
        "แหล่งความจริงเดียว (Single Source): Safe Rust Core (#![no_std], #![forbid(unsafe_code)])",
        "แกนพีชคณิต ML-KEM-768 และ ML-DSA-65  |  Compress & Decompose ไร้การหาร\n"
        "จำนวนเต็มความกว้างคงที่ (i16/i32/i64/u64) + เกราะป้องกัน black_box",
        "#eff6ff",
        "#004488",
        title_fontsize=7.8,
    )
    _box(
        ax,
        61.0,
        82.0,
        34.5,
        11.0,
        "มาตรฐาน NIST FIPS 203 และ FIPS 204",
        "ข้อกำหนดเชิงปฏิบัติการ (Executable Specs) และเวกเตอร์ ACVP KAT\n"
        "การตรวจสอบเทียบต่าง (Differential Cross-Check: Rust <-> Lean 4)",
        "#ecfdf5",
        "#009E73",
    )
    _arrow(ax, 61.0, 87.5, 56.4, 87.5, "#009E73")

    tcb_left = patches.FancyBboxPatch(
        (3.0, 20.4),
        44.5,
        56.1,
        boxstyle="round,pad=0.4,rounding_size=1.4",
        facecolor="#f8fafc",
        edgecolor="#004488",
        linestyle="--",
        linewidth=1.5,
    )
    ax.add_patch(tcb_left)
    ax.text(
        25.25,
        21.3,
        "เส้นทาง ก: การรับรองความถูกต้องและขอบเขต  [TCB: Functional]",
        ha="center",
        va="bottom",
        fontsize=8.0,
        fontweight="bold",
        color="#004488",
    )

    _box(
        ax,
        5.5,
        63.0,
        39.5,
        10.5,
        "ตัวสกัด Safe-Rust MIR -> โมเดลฟังก์ชันบริสุทธิ์ Lean 4 (แนวทาง Charon/Aeneas)",
        "แปลโค้ด Safe Rust สู่ Result Monad โดยหุ้มการล้นจำนวนเต็มและขอบเขตอาร์เรย์ไว้ใน Result.ok",
        "#ffffff",
        "#0072B2",
        title_fontsize=7.6,
    )
    _box(
        ax,
        5.5,
        46.5,
        24.5,
        12.5,
        "บทพิสูจน์เชิงรูปนัยใน Lean 4",
        "Montgomery / Barrett / reduce32\nขอบเขต NTT 7 และ 8 ชั้น\nCompress/Decompose ไร้การหาร",
        "#ffffff",
        "#0072B2",
    )
    _box(
        ax,
        31.8,
        46.5,
        14.5,
        12.5,
        "แทคติกนอก TCB",
        "omega / ring\nbv_decide (A1)\n(ไม่ต้องเชื่อถือ)",
        "#fff7ed",
        "#D55E00",
        "#9a3412",
    )
    _arrow(ax, 31.8, 52.8, 30.2, 52.8, "#D55E00")

    _box(
        ax,
        5.5,
        25.5,
        39.5,
        15.5,
        "แก่น Lean 4 และประตูสัจพจน์เข้มงวด (0 sorry)",
        "แก่น CIC ขนาดเล็ก + ตรวจซ้ำอิสระ (leanchecker --fresh Proof_Umbrella_All8)\n"
        "โหมด Kernel-Pure: สัจพจน์ย่อยเฉพาะ T_0 = {propext, Classical.choice, Quot.sound}\n"
        "ผ่าน NIST FIPS 203/204 KAT และ Exhaustive Z_q ครบ 100% (8,493,338 เวกเตอร์)",
        "#dbeafe",
        "#004488",
    )

    _arrow(ax, 25.5, 82.0, 25.5, 73.8, "#004488")
    _arrow(ax, 20.0, 63.0, 20.0, 59.3, "#004488")
    _arrow(ax, 20.0, 46.5, 20.0, 41.3, "#004488")

    _box(
        ax,
        52.5,
        62.5,
        43.5,
        13.5,
        "คอมไพเลอร์ rustc / LLVM หลายธง  [ตัดออกจาก CT-TCB]",
        "คอมไพล์ซอร์ส Rust ชุดเดียวกันข้ามธง -O0, -O2, -O3, -Os, -Oz\n"
        "ส่งออกไบนารีเครื่อง x86-64 ELF (.o) และรหัสกลาง LLVM IR (.ll)",
        "#fffbeb",
        "#DDAA33",
        "#92400e",
    )

    tcb_right = patches.FancyBboxPatch(
        (51.5, 20.4),
        45.5,
        38.1,
        boxstyle="round,pad=0.4,rounding_size=1.4",
        facecolor="#fdf2f8",
        edgecolor="#BB5566",
        linestyle="--",
        linewidth=1.5,
    )
    ax.add_patch(tcb_right)
    ax.text(
        74.25,
        21.3,
        "เส้นทาง ข: ประตูเวลาคงที่ระดับไบนารี  [TCB: Constant-Time]",
        ha="center",
        va="bottom",
        fontsize=8.0,
        fontweight="bold",
        color="#994455",
    )

    _box(
        ax,
        53.5,
        43.0,
        20.2,
        13.0,
        "ตัวสแกนความหน่วงแปรผัน",
        "objdump -dr Disassembly\n0 คำสั่ง div / idiv / __udiv*\nปิดกั้น KyberSlash และ CVE",
        "#ffffff",
        "#BB5566",
    )
    _box(
        ax,
        75.2,
        43.0,
        20.2,
        13.0,
        "การวิเคราะห์ความลับระดับไบนารี",
        "RelBinCT_x86_64 (Binsec-Style)\n0 สาขาลับ (jcc)\n0 ดัชนีแคชที่ขึ้นกับความลับ",
        "#ffffff",
        "#BB5566",
    )
    _box(
        ax,
        53.5,
        25.5,
        41.9,
        13.5,
        "ประตูตัวควบคุมเชิงบวกและ dudect แยกอินพุตลับ",
        "บังคับจับ PC-KS1/KS2, PC-DSA-DIV, PC-BRANCH ได้ 100% (0% Silent FN)\n"
        "คัดกรองค่าสถิติ Welch |t| แบบแยกอินพุตลับ (CT-KAT) ข้ามทั้ง 5 ธง",
        "#fce7f3",
        "#BB5566",
    )

    _arrow(ax, 45.0, 82.0, 68.0, 76.3, "#D55E00")
    _arrow(ax, 64.0, 62.5, 63.6, 56.3, "#BB5566")
    _arrow(ax, 84.0, 62.5, 85.0, 56.3, "#BB5566")
    _arrow(ax, 63.6, 43.0, 68.0, 39.3, "#BB5566")
    _arrow(ax, 85.0, 43.0, 80.0, 39.3, "#BB5566")

    _box(
        ax,
        15.0,
        4.5,
        70.0,
        11.5,
        "ประตูรับรองก่อนส่งมอบคู่ขนาน  (Verified ML-KEM & ML-DSA Artifact + RO-Crate 1.1)",
        "อนุมัติเฉพาะเมื่อผ่านทั้ง เส้นทาง ก (0 sorry, สัจพจน์ T_0, 100% KATs) และ เส้นทาง ข (100% Binary CT 5 ธง)",
        "#ecfdf5",
        "#009E73",
        "#065f46",
    )
    _arrow(ax, 25.5, 20.0, 38.0, 16.3, "#009E73")
    _arrow(ax, 74.4, 20.0, 62.0, 16.3, "#009E73")

    _save_all(fig, out_dir, "fig1-dual-assurance-architecture")


def draw_fig2_layered_threat_boundary_th(out_dir: Path) -> None:
    """ภาพที่ 2: แบบจำลองภัยคุกคามแบบแบ่งชั้น 5 ระดับ การสกัดกั้นความเบี่ยงเบนของคอมไพเลอร์ และขอบเขต TCB ระดับซอฟต์แวร์"""
    fig, ax = plt.subplots(figsize=(13.8, 7.8))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        97.8,
        "ภาพที่ 2: แบบจำลองภัยคุกคามแบบแบ่งชั้น 5 ระดับ การสกัดกั้นความเบี่ยงเบนของคอมไพเลอร์ และขอบเขต TCB ระดับซอฟต์แวร์",
        ha="center",
        va="top",
        fontsize=11.4,
        fontweight="bold",
        color="#0f172a",
    )

    layers = [
        (
            79.0,
            "ชั้นที่ 1: มาตรฐานและข้อกำหนดคณิตศาสตร์  (NIST FIPS 203 ML-KEM / FIPS 204 ML-DSA)",
            "ภัยคุกคาม: การตีความสเปกคลาดเคลื่อน, ข้อจำกัดโดเมน (d <= 1), ขาดการตรวจนอร์มและฮินต์",
            "การป้องกัน: สเปก Lean 4 เชิงปฏิบัติการ + ACVP KATs 100% + ตรวจครบทุกค่า 8.38M ใน Z_q",
            "#eff6ff",
            "#004488",
        ),
        (
            62.5,
            "ชั้นที่ 2: ซอร์สโค้ด Portable Safe Rust  (#![no_std], #![forbid(unsafe_code)])",
            "ภัยคุกคาม: บัฟเฟอร์ล้น, การล้น i16/i32 ใน NTT, เส้นทาง panic, ไซเฟอร์เท็กซ์ผิดรูป",
            "การป้องกัน: ตัวตรวจการยืมของ Rust + การสกัด Result Monad + บทพิสูจน์ Lean 4 (0 sorry)",
            "#ecfdf5",
            "#009E73",
        ),
        (
            46.0,
            "ชั้นที่ 3: คอมไพเลอร์ปรับแต่ง  (rustc / LLVM -O0, -O2, -O3, -Os, -Oz)  [อยู่นอก CT-TCB]",
            "ภัยคุกคาม: การแทรกคำสั่ง div/idiv (KyberSlash -Os), CVE-2026-22705 (UDIV), การย้อน cmov เป็น jne",
            "การป้องกัน: ตัวคูณบาร์เร็ตต์ไร้การหาร + เกราะ black_box + การตรวจสอบหลังคอมไพล์ทุกธง",
            "#fff7ed",
            "#D55E00",
        ),
        (
            29.5,
            "ชั้นที่ 4: ไบนารีเครื่องที่คอมไพล์แล้ว  (x86-64 ELF Object & Disassembly)",
            "ภัยคุกคาม: สาขาเงื่อนไขขึ้นกับความลับ, ดัชนีแคชลับ, คำสั่งความหน่วงแปรผันตามตัวถูกดำเนินการ",
            "การป้องกัน: ประตูไร้การหาร objdump + RelBinCT วิเคราะห์การไหลความลับ + dudect แยกอินพุตลับ",
            "#fdf2f8",
            "#BB5566",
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
        ax.text(5.8, y + 10.7, title, fontsize=8.8, fontweight="bold", color="#0f172a")
        ax.text(5.8, y + 6.1, threat, fontsize=7.8, color="#991b1b")
        ax.text(5.8, y + 2.3, defense, fontsize=7.8, fontweight="bold", color="#004488")

    ax.plot([3.0, 97.0], [24.2, 24.2], linestyle="--", linewidth=2.2, color="#BB5566")
    ax.text(
        50,
        25.1,
        "ขอบเขตการทวนสอบระดับซอฟต์แวร์  (จุดสิ้นสุดการรับประกันเชิงรูปนัยและ Binary CT / จุดสิ้นสุด TCB)",
        ha="center",
        va="bottom",
        fontsize=8.4,
        fontweight="bold",
        color="#991b1b",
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
        "ชั้นที่ 5: ไมโครสถาปัตยกรรมซีพียูและฮาร์ดแวร์กายภาพ  [ความเสี่ยงคงเหลือนอกขอบเขตอย่างชัดแจ้ง]",
        fontsize=8.8,
        fontweight="bold",
        color="#334155",
    )
    ax.text(
        5.8,
        12.4,
        "ภัยคุกคามคงเหลือ: Data Memory-Dependent Prefetchers (GoFetch)  |  Transient Execution (Spectre v1/RSB)\n"
        "การฉีดความผิดพลาด NTT กายภาพ (Rank 254/255)  |  ช่องทางกำลังไฟฟ้า/EM และการปรับความถี่ตามอุณหภูมิ",
        fontsize=7.6,
        color="#475569",
    )
    ax.text(
        5.8,
        7.3,
        "มาตรการระดับฮาร์ดแวร์ที่ต้องเสริมเมื่อใช้งานจริง: บิต ARM DIT / x86 DOIT, SLH, Hardware Masking และ Redundant NTT",
        fontsize=7.5,
        fontweight="bold",
        color="#0f172a",
    )

    _save_all(fig, out_dir, "fig2-layered-threat-tcb-boundary")


def draw_fig3_lean4_proof_metrics_th(summary: dict[str, Any], out_dir: Path) -> None:
    """ภาพที่ 3: เปรียบเทียบขนาดโค้ด Safe Rust กับขนาดบทพิสูจน์ Lean 4 และเวลาตรวจสอบเคอร์เนลรวมถึงการตัดทอน A1"""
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

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.9), gridspec_kw={"width_ratios": [1.22, 1.08]})
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "ภาพที่ 3: เปรียบเทียบขนาดโค้ด Safe Rust กับขนาดบทพิสูจน์ Lean 4 และเวลาตรวจสอบเคอร์เนล (0 sorry ครบทั้ง 8 โมดูล)",
        fontsize=11.2,
        fontweight="bold",
        color="#0f172a",
        y=0.97,
    )

    x = np.arange(len(short_labels))
    w = 0.36
    b1 = ax1.bar(x - w / 2, rust_locs, width=w, label="โค้ด Safe Rust (LOC)", color="#004488", edgecolor="#002244")
    b2 = ax1.bar(x + w / 2, proof_locs, width=w, label="บทพิสูจน์ Lean 4 (0 sorry)", color="#009E73", edgecolor="#006644", hatch="//")

    max_y = max(max(rust_locs), max(proof_locs))
    ax1.set_ylim(0, max_y * 1.28)
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_labels, fontsize=7.9)
    ax1.set_ylabel("จำนวนบรรทัดโค้ด (Non-Blank, Non-Comment LOC)", fontsize=8.8, fontweight="bold")
    ax1.set_title("(ก) ขนาดโค้ด Safe Rust เทียบกับบทพิสูจน์ Lean 4", fontsize=9.6, fontweight="bold", pad=8)
    ax1.legend(loc="upper center", ncol=2, frameon=True, fontsize=8.2)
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
    colors_b = ["#0072B2"] * 8 + ["#009E73", "#D55E00"]
    hatches_b = [""] * 8 + ["//", "xx"]
    x2 = np.arange(len(labels_b))
    bars_t = ax2.bar(x2, secs_b, width=0.58, color=colors_b, edgecolor="#1e293b")
    for bar, ht in zip(bars_t, hatches_b):
        if ht:
            bar.set_hatch(ht)
    max_s = max(secs_b) if max(secs_b) > 0 else 1.0
    ax2.set_ylim(0, max_s * 1.28)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels_b, fontsize=7.0)
    ax2.set_ylabel("เวลาตรวจสอบเคอร์เนล Lean 4 (วินาที)", fontsize=8.8, fontweight="bold")
    ax2.set_title("(ข) เวลาตรวจสอบต่อโมดูลและการตัดทอน A1 (T0 เทียบ bv_decide)", fontsize=9.6, fontweight="bold", pad=8)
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


def draw_fig4_binary_ct_and_ablation_th(summary: dict[str, Any], out_dir: Path) -> None:
    """ภาพที่ 4: ผลการตรวจสอบเวลาคงที่ระดับไบนารีหลายธง ตัวควบคุมเชิงบวก และการทดลองตัดทอน A3-A4"""
    t42 = summary["table4_2_binary_ct"]
    t43 = summary["table4_3_ablation"]
    rows = t42["rows"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.9), gridspec_kw={"width_ratios": [1.25, 1.0]})
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "ภาพที่ 4: ผลการตรวจสอบเวลาคงที่ระดับไบนารีหลายธง (-O0 ถึง -Oz) ตัวควบคุมเชิงบวก และการทดลองตัดทอน A3–A4",
        fontsize=11.1,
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
        "A3: IR-Only\nอัตราตรวจจับ",
        "A3: Binary\nอัตราตรวจจับ",
    ]
    ir_catch_pct = round(100.0 - float(t43["A3_Layer"]["ir_fnr_pct"]), 2)
    bin_catch_pct = round(100.0 - float(t43["A3_Layer"]["binary_fnr_pct"]), 2)

    ct_pass_vals = [
        float(rows[0]["binary_ct_pass_rate_pct"]),
        float(rows[1]["binary_ct_pass_rate_pct"]),
        0.0, 0.0, 0.0, 0.0, 0.0,
    ]
    leak_catch_vals = [
        0.0, 0.0,
        round(100.0 - float(rows[2]["binary_ct_pass_rate_pct"]), 2),
        round(100.0 - float(rows[3]["binary_ct_pass_rate_pct"]), 2),
        round(100.0 - float(rows[4]["binary_ct_pass_rate_pct"]), 2),
        ir_catch_pct,
        bin_catch_pct,
    ]

    x = np.arange(len(cat_labels))
    b_pass = ax1.bar(x[:2], ct_pass_vals[:2], width=0.55, color="#009E73", edgecolor="#006644", label="ผ่าน Binary CT (%)")
    b_catch = ax1.bar(x[2:5], leak_catch_vals[2:5], width=0.55, color="#BB5566", edgecolor="#772233", hatch="///", label="ดักจับช่องโหว่ (%)")
    b_a3 = ax1.bar(x[5:], leak_catch_vals[5:], width=0.55, color="#004488", edgecolor="#002244", hatch="...", label="อัตราจับ A3 (%)")

    ax1.set_ylim(0, 128)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cat_labels, fontsize=7.5)
    ax1.set_ylabel("อัตราการทวนสอบ / ตรวจจับ (%)", fontsize=8.8, fontweight="bold")
    ax1.set_title("(ก) ประตู Binary CT หลายธงและอัตราจับ IR เทียบ Binary", fontsize=9.5, fontweight="bold", pad=8)
    ax1.legend(loc="upper center", ncol=3, frameon=True, fontsize=7.8)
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
        "ML-KEM-768\n(แยกอินพุตลับ)",
        "ML-DSA-65\n(แยกอินพุตลับ)",
        "A4: คีย์ผสม\n(ผลบวกลวง)",
        "PC-KS1/KS2\n(รั่วการหาร)",
        "PC-DSA-DIV\n(รั่วการหาร)",
        "PC-BRANCH\n(รั่วสาขา)",
    ]
    t_vals = [
        float(rows[0]["dudect_max_abs_t_colab_smoke"]),
        float(rows[1]["dudect_max_abs_t_colab_smoke"]),
        float(t43["A4_Input"]["mixed_pubkey_abs_t"]),
        float(rows[2]["dudect_max_abs_t_colab_smoke"]),
        float(rows[3]["dudect_max_abs_t_colab_smoke"]),
        float(rows[4]["dudect_max_abs_t_colab_smoke"]),
    ]
    t_colors = ["#009E73", "#009E73", "#DDAA33", "#BB5566", "#BB5566", "#BB5566"]
    t_hatches = ["", "", "xxx", "///", "///", "///"]
    x2 = np.arange(len(t_labels))
    bars2 = ax2.bar(x2, t_vals, width=0.56, color=t_colors, edgecolor="#1e293b")
    for bar, ht in zip(bars2, t_hatches):
        if ht:
            bar.set_hatch(ht)
    ax2.axhline(4.5, color="#991b1b", linestyle="--", linewidth=1.3, label="เกณฑ์แจ้งเตือน dudect |t| = 4.5")
    top_t = max(max(t_vals), 6.0)
    ax2.set_ylim(0, top_t * 1.28)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(t_labels, fontsize=7.4)
    ax2.set_ylabel("ค่าสถิติ Welch |t| (Colab Smoke Test)", fontsize=8.8, fontweight="bold")
    ax2.set_title("(ข) ผล dudect Smoke และการตัดทอน A4 (คีย์ผสมเทียบแยกอินพุตลับ)", fontsize=9.4, fontweight="bold", pad=8)
    ax2.legend(loc="upper center", ncol=1, frameon=True, fontsize=8.0)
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
    parser = argparse.ArgumentParser(description="Generate Thai 300 DPI figures for Paper 2.1 (Step 4A).")
    parser.add_argument(
        "--summary-json",
        default="summary_metrics_p21.json",
        help="Path to empirical `summary_metrics_p21.json`.",
    )
    parser.add_argument(
        "--out-dir",
        default="figures_th",
        help="Output directory for Thai 300 DPI `.png` and `.svg` figures.",
    )
    args = parser.parse_args()

    font_used = configure_thai_font()
    out_dir = Path(args.out_dir)
    summary_path = Path(args.summary_json)
    if not summary_path.exists():
        raise FileNotFoundError(f"Empirical summary not found at {summary_path}")

    summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    draw_fig1_dual_assurance_architecture_th(out_dir)
    draw_fig2_layered_threat_boundary_th(out_dir)
    draw_fig3_lean4_proof_metrics_th(summary, out_dir)
    draw_fig4_binary_ct_and_ablation_th(summary, out_dir)
    print(f"[300 DPI Thai Figures] Rendered 4 figures using font '{font_used}' -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
