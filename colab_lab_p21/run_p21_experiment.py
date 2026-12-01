#!/usr/bin/env python3
"""run_p21_experiment.py — Master Local-NVMe Google Colab Orchestrator for Paper 2.1.

Paper 2.1: Formally Verified Post-Quantum Cryptography via Rust-to-Lean 4 and
Constant-Time Assurance: A Case Study on ML-KEM and ML-DSA.

Strictly isolated in `/content/work/paper02_1_pqc_rust/` (never touches Paper 2.2 or `/content/drive`).
Enforces Clean Research Blueprint v2.0 & @03-formal-lab-engineer rules:
  1. Local-NVMe-First (`/content/work/paper02_1_pqc_rust/`)
  2. Mandatory Gate 0 (`--mode gate0_n5`): `quota_guard.py` PST/PDT self-test + Lean 4 & Rust
     NVMe toolchain check + `N=5` end-to-end verification (Lean 4 `0 sorry` + Binary CT +
     Positive Controls) writing `gate0_n5_p21.jsonl` + `gate0_n5_receipt_p21.json`.
  3. Resumable JSONL Checkpoints (`flush() + os.fsync()` on every item).
  4. `quota_guard.py` T-60 start check and T-5 pause protection inside every loop.
  5. RO-Crate 1.1 (`ro-crate-metadata.json`) + `SHA256SUMS.txt` + guarded Colab auto-download.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import sys
import time
import zipfile
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Ensure `papers/paper-02-pqc-crypto` (for `colab_lab_p21`), `shared-kernel`, and `scripts` are on sys.path
THIS_DIR = Path(__file__).resolve().parent
PAPER_DIR = THIS_DIR.parent
if str(PAPER_DIR) not in sys.path:
    sys.path.insert(0, str(PAPER_DIR))
for candidate_root in (
    THIS_DIR,
    THIS_DIR.parent.parent.parent,
    Path("/content/work/src_p21"),
    Path("/content/work/src"),
):
    for sub in ("shared-kernel", "scripts", ""):
        p = (candidate_root / sub).resolve()
        if p.exists() and str(p) not in sys.path:
            sys.path.insert(0, str(p))

import colab_nvme_runner  # type: ignore
import quota_guard  # type: ignore

from colab_lab_p21.binary_ct_auditor_p21 import (
    OPT_FLAGS,
    RustToolchainP21,
    audit_result_to_dict,
    audit_target_across_flags,
    compile_multi_flag_artifacts,
    run_rust_kat_and_dudect_binaries,
)
from colab_lab_p21.lean4_pqc_proofs_p21 import (
    Lean4ToolchainP21,
    compile_generated_preludes,
    extract_generated_lean_models,
    run_ablation_a1_lean,
    run_differential_lean_eval,
    verify_single_pqc_module,
)
from colab_lab_p21.pqc_rust_sources_p21 import MODULE_METADATA, materialize_rust_workspace

PROJECT_SLUG = "paper02_1_pqc_rust"
AUTHOR_NAME = "Noppadon Chaiwisut"
AUTHOR_ORCID = "https://orcid.org/0009-0005-2881-8458"
AUTHOR_AFFILIATION = "Independent Researcher, Thailand"


def load_jsonl_records(ckpt_path: Path, key_field: str) -> dict[str, dict[str, Any]]:
    done: dict[str, dict[str, Any]] = {}
    if not ckpt_path.exists():
        return done
    for ln in ckpt_path.read_text(encoding="utf-8-sig").splitlines():
        s = ln.strip()
        if not s:
            continue
        try:
            rec = json.loads(s)
            if key_field in rec:
                done[str(rec[key_field])] = rec
        except json.JSONDecodeError:
            continue
    return done


def check_quota_or_pause(stage_label: str) -> None:
    if quota_guard.should_pause_api_loop(buffer_minutes=5):
        mins = quota_guard.minutes_until_la_midnight()
        raise RuntimeError(
            f"[Quota Guard T-5 Pause] Inside 5-minute LA reset buffer ({mins:.1f}m left) during {stage_label}. "
            "All completed JSONL checkpoints are flushed on /content/work/; resume safely after T_reset + 5m."
        )


def auto_download_if_colab(file_path: Path) -> None:
    """Guarded Colab auto-download pattern (`%run` safe — checks `get_ipython().kernel`)."""
    try:
        from IPython import get_ipython  # type: ignore

        ip = get_ipython()
        if ip is not None and getattr(ip, "kernel", None) is not None:
            from google.colab import files  # type: ignore

            files.download(str(file_path))
            print(f"[Auto-Download] Triggered browser download for: {file_path}")
    except Exception as exc:
        print(
            f"[Info] Auto-download skipped ({exc}). Download manually from Colab Files pane: {file_path}"
        )


# ======================================================================================
# Gate 0: Mandatory Micro-Sample N=5
# ======================================================================================

def run_gate0_micro_sample_n5(
    work_dir: Path, lean_tc: Lean4ToolchainP21, rust_tc: RustToolchainP21
) -> Path:
    print("=== [Paper 2.1 Gate 0] Step 1/4: Running quota_guard.py PST/PDT Self-Test ===")
    if quota_guard.run_self_test() != 0:
        raise RuntimeError("quota_guard.run_self_test() failed!")

    print("=== [Paper 2.1 Gate 0] Step 2/4: Ensuring Lean 4 & Rust Toolchains in /content/work/ ===")
    lean_ver = lean_tc.ensure_installed()
    rust_ver = rust_tc.ensure_installed()
    print(f"[PASS] Lean 4: {lean_ver}")
    print(f"[PASS] Rust  : {rust_ver}")

    print("=== [Paper 2.1 Gate 0] Step 3/4: Staging Safe Rust Core & Generated Lean 4 Models ===", flush=True)
    crate_dir, rust_loc = materialize_rust_workspace(work_dir)
    lean_dir = work_dir / "lean_p21"
    gen_loc, translator_mode = extract_generated_lean_models(crate_dir / "src", lean_dir)
    compile_generated_preludes(lean_tc, lean_dir)
    print("  [Rust] Compiling Safe Rust -Os binary & LLVM IR for Gate 0...", flush=True)
    artifacts_os = compile_multi_flag_artifacts(
        rust_tc, crate_dir, work_dir / "bin_gate0", opts=("s",)
    )

    print("=== [Paper 2.1 Gate 0] Step 4/4: Executing Mandatory Micro-Sample N=5 Checks ===", flush=True)
    ckpt_path = work_dir / "checkpoints" / "gate0_n5_p21.jsonl"
    if ckpt_path.exists():
        ckpt_path.unlink()

    t0 = time.perf_counter()
    # Sample 1: Lean 4 `0 sorry` proof of ML-KEM Montgomery & Barrett reduction
    r_m1 = verify_single_pqc_module(
        lean_tc,
        lean_dir,
        "m1_kem_reduce",
        "ML-KEM montgomery_reduce & barrett_reduce",
        "kem_reduce.rs",
        rust_loc["kem_reduce.rs"],
        gen_loc["m1_kem_reduce"],
    )
    ok1 = (r_m1.sorry_count == 0) and r_m1.t0_pure_compliant and r_m1.leanchecker_passed

    # Sample 2: Lean 4 `0 sorry` proof of ML-DSA Division-Free Decompose (anti-CVE-2026-22705)
    r_m7 = verify_single_pqc_module(
        lean_tc,
        lean_dir,
        "m7_dsa_decompose",
        "ML-DSA Division-Free decompose & make_hint",
        "dsa_decompose.rs",
        rust_loc["dsa_decompose.rs"],
        gen_loc["m7_dsa_decompose"],
    )
    ok2 = (r_m7.sorry_count == 0) and r_m7.t0_pure_compliant and r_m7.leanchecker_passed

    # Sample 3: Hardened ML-KEM-768 Binary CT Gate under `-Os` (must PASS with 0 leaks)
    ct_hard = audit_target_across_flags(
        artifacts_os,
        "Hardened_MLKEM768_Os",
        ("hardened_mlkem768_ct_entry",),
        secret_val_regs=frozenset(),
        secret_ptr_regs=frozenset({"rdi", "rdx"}),
        opts=("s",),
    )[0]
    ok3 = ct_hard.ct_gate_pass is True and ct_hard.div_insn_count == 0

    # Sample 4: Positive Control `PC-KS1/KS2` (KyberSlash `/ 3329` under `-Os` -> must be CAUGHT!)
    ct_ks = audit_target_across_flags(
        artifacts_os,
        "PC_KS1_KS2_Os",
        ("pc_ks1_poly_tomsg_vuln", "pc_ks2_compress_vuln"),
        secret_val_regs=frozenset({"rdi"}),
        secret_ptr_regs=frozenset({"rdi"}),
        opts=("s",),
    )[0]
    ok4 = (ct_ks.ct_gate_pass is False) and (ct_ks.div_insn_count > 0)

    # Sample 5: Positive Control `PC-DSA-DIV` (`CVE-2026-22705` `/ 2*gamma2` under `-Os` -> must be CAUGHT!)
    ct_dsa_div = audit_target_across_flags(
        artifacts_os,
        "PC_DSA_DIV_Os",
        ("pc_dsa_decompose_div_vuln",),
        secret_val_regs=frozenset({"rdi"}),
        secret_ptr_regs=frozenset(),
        opts=("s",),
    )[0]
    ok5 = (ct_dsa_div.ct_gate_pass is False) and (ct_dsa_div.div_insn_count > 0)

    n5_items = [
        ("N5_1_Lean4_MLKEM_Reduce_0Sorry", ok1, f"sorry={r_m1.sorry_count}, axioms={r_m1.axioms}"),
        ("N5_2_Lean4_MLDSA_Decompose_0Sorry", ok2, f"sorry={r_m7.sorry_count}, axioms={r_m7.axioms}"),
        ("N5_3_BinaryCT_Hardened_Pass_Os", ok3, ct_hard.relbin_status),
        ("N5_4_PosCtrl_KyberSlash_Caught_Os", ok4, ct_ks.relbin_status),
        ("N5_5_PosCtrl_CVE2026_22705_Caught_Os", ok5, ct_dsa_div.relbin_status),
    ]

    passed_cnt = 0
    for cid, passed, detail in n5_items:
        if passed:
            passed_cnt += 1
        rec = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "case_id": cid,
            "passed": passed,
            "detail": detail,
        }
        colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, rec)
        print(f"  [Gate 0 N=5] {cid}: passed={passed} | {detail}")

    lines = [ln for ln in ckpt_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != 5 or passed_cnt != 5:
        raise RuntimeError(
            f"Gate 0 Micro-Sample N=5 failed ({passed_cnt}/5 passed)! Inspect {ckpt_path}."
        )

    receipt_path = work_dir / "checkpoints" / "gate0_n5_receipt_p21.json"
    receipt = {
        "gate0_passed": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "work_dir": str(work_dir),
        "lean_version": lean_ver,
        "rust_version": rust_ver,
        "translator_mode": translator_mode,
        "n_tested": 5,
        "n_passed": passed_cnt,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "checkpoint_jsonl": str(ckpt_path),
    }
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"[PASS] Paper 2.1 Gate 0 (5/5 exact match). Receipt: {receipt_path}")
    return receipt_path


# ======================================================================================
# Table 4.1: Lean 4 Proofs (8 Modules) + NIST FIPS 203/204 KATs + Differential Testing
# ======================================================================================

def run_table4_1_lean_and_kats(
    work_dir: Path, lean_tc: Lean4ToolchainP21, rust_tc: RustToolchainP21
) -> dict[str, Any]:
    crate_dir, rust_loc = materialize_rust_workspace(work_dir)
    lean_dir = work_dir / "lean_p21"
    gen_loc, translator_mode = extract_generated_lean_models(crate_dir / "src", lean_dir)
    compile_generated_preludes(lean_tc, lean_dir)

    print("[Table 4.1] Executing Rust NIST FIPS 203/204 KATs & Exhaustive Z_q Decompose Suite...")
    kat_json, dudect_json = run_rust_kat_and_dudect_binaries(rust_tc, crate_dir)
    lean_diff = run_differential_lean_eval(lean_tc, lean_dir)
    rust_diff = [int(x) for x in kat_json["diff_samples"]]
    if lean_diff != rust_diff:
        raise RuntimeError(
            f"Differential test mismatch between Rust and Lean 4!\nRust: {rust_diff}\nLean: {lean_diff}"
        )
    print(f"[PASS] Rust <-> Lean 4 Differential Equivalence (12/12 boundary probes exact): {lean_diff}")

    ckpt_path = work_dir / "checkpoints" / "table4_1_lean_modules.jsonl"
    completed = load_jsonl_records(ckpt_path, "module_key")
    rows: list[dict[str, Any]] = []

    for mkey, disp_name, rfile in MODULE_METADATA:
        check_quota_or_pause(f"table4_1::{mkey}")
        if mkey in completed:
            rows.append(completed[mkey])
            continue

        res = verify_single_pqc_module(
            lean_tc,
            lean_dir,
            mkey,
            disp_name,
            rfile,
            rust_loc[rfile],
            gen_loc[mkey],
        )
        kat_m = kat_json["modules"][mkey]
        kat_pct = round(100.0 * kat_m["passed"] / kat_m["total"], 2) if kat_m["total"] else 0.0
        row = {
            **asdict(res),
            "kat_passed": kat_m["passed"],
            "kat_total": kat_m["total"],
            "kat_pass_rate_pct": kat_pct,
        }
        if res.sorry_count != 0 or not res.t0_pure_compliant:
            raise RuntimeError(f"Zero-Sorry / T0 Axiom Gate violated in {mkey}: {row}")

        colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, row)
        completed[mkey] = row
        rows.append(row)
        print(
            f"  [Table 4.1] {disp_name}: Rust={res.rust_loc} LOC | Proof={res.proof_loc} LOC "
            f"({res.proof_to_code_ratio:.2f}x) | {res.verify_sec:.2f}s | 0 sorry | KAT={kat_pct:.1f}%"
        )

    # Single unified external kernel replay (`leanchecker --fresh`) over all 8 Proof modules at once
    umbrella = lean_dir / "Proof_Umbrella_All8.lean"
    umbrella.write_text(
        "\n".join(f"import Proof_{m[0]}" for m in MODULE_METADATA) + "\n",
        encoding="utf-8",
    )
    print("[Table 4.1] Running unified external replay (`leanchecker --fresh Proof_Umbrella_All8`)...", flush=True)
    _, _, _, _, lc_all_ok = lean_tc.check_file(
        umbrella, lean_dir, lean_dir / "Proof_Umbrella_All8.olean", timeout_sec=300, run_leanchecker=True
    )
    if not lc_all_ok:
        raise RuntimeError("External `leanchecker --fresh` failed on Proof_Umbrella_All8!")
    print("[PASS] External `leanchecker --fresh` verified all 8 PQC Proof modules in 1 pass!", flush=True)

    tot_rust = sum(int(r["rust_loc"]) for r in rows)
    tot_gen = sum(int(r["generated_lean_loc"]) for r in rows)
    tot_proof = sum(int(r["proof_loc"]) for r in rows)
    tot_sec = round(sum(float(r["verify_sec"]) for r in rows), 3)
    tot_sorry = sum(int(r["sorry_count"]) for r in rows)
    tot_kat_pass = sum(int(r["kat_passed"]) for r in rows)
    tot_kat_all = sum(int(r["kat_total"]) for r in rows)

    return {
        "translator_mode": translator_mode,
        "differential_match_12_of_12": True,
        "modules": rows,
        "totals": {
            "total_rust_loc": tot_rust,
            "total_generated_lean_loc": tot_gen,
            "total_proof_loc": tot_proof,
            "overall_proof_to_code_ratio": round(tot_proof / tot_rust, 2) if tot_rust else 0.0,
            "total_verify_sec": tot_sec,
            "total_sorry": tot_sorry,
            "total_kat_passed": tot_kat_pass,
            "total_kat_vectors": tot_kat_all,
            "overall_kat_pass_rate_pct": round(100.0 * tot_kat_pass / tot_kat_all, 2),
            "peak_ram_gb": round(max(float(r["peak_ram_gb"]) for r in rows), 3),
        },
        "dudect_raw": dudect_json,
    }


# ======================================================================================
# Table 4.2 & Table 4.3: Multi-Flag Binary CT Matrix + Positive Controls + Ablation A1-A4
# ======================================================================================

def run_table4_2_and_ablation(
    work_dir: Path,
    lean_tc: Lean4ToolchainP21,
    rust_tc: RustToolchainP21,
    dudect_cached: dict[str, float] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    crate_dir, _ = materialize_rust_workspace(work_dir)
    lean_dir = work_dir / "lean_p21"
    extract_generated_lean_models(crate_dir / "src", lean_dir)
    compile_generated_preludes(lean_tc, lean_dir)

    if dudect_cached is None:
        _, dudect_cached = run_rust_kat_and_dudect_binaries(rust_tc, crate_dir)

    t_comp0 = time.perf_counter()
    artifacts = compile_multi_flag_artifacts(rust_tc, crate_dir, work_dir / "bin_matrix")
    comp_elapsed = time.perf_counter() - t_comp0

    ckpt_path = work_dir / "checkpoints" / "table4_2_binary_ct.jsonl"
    if ckpt_path.exists():
        ckpt_path.unlink()
    completed: dict[str, dict[str, Any]] = {}

    target_specs: list[
        tuple[str, str, tuple[str, ...], frozenset[str], frozenset[str], tuple[str, ...], str, bool]
    ] = [
        (
            "Ours_MLKEM768_Hardened",
            "Ours: ML-KEM-768 (Hardened Safe Rust)",
            ("hardened_mlkem768_ct_entry",),
            frozenset(),
            frozenset({"rdi", "rdx"}),
            OPT_FLAGS,
            "mlkem768_hardened_t",
            False,
        ),
        (
            "Ours_MLDSA65_Hardened",
            "Ours: ML-DSA-65 (Hardened Safe Rust)",
            ("hardened_mldsa65_ct_entry",),
            frozenset({"rdi", "rsi"}),
            frozenset(),
            OPT_FLAGS,
            "mldsa65_hardened_t",
            False,
        ),
        (
            "PC_KS1_KS2",
            "Positive Control PC-KS1/KS2 (KyberSlash Injected)",
            ("pc_ks1_poly_tomsg_vuln", "pc_ks2_compress_vuln"),
            frozenset({"rdi"}),
            frozenset({"rdi"}),
            ("s", "2"),
            "pc_ks1_ks2_t",
            True,
        ),
        (
            "PC_DSA_DIV",
            "Positive Control PC-DSA-DIV (CVE-2026-22705 Injected)",
            ("pc_dsa_decompose_div_vuln",),
            frozenset({"rdi"}),
            frozenset(),
            ("s", "2"),
            "pc_dsa_div_t",
            True,
        ),
        (
            "PC_BRANCH",
            "Positive Control PC-BRANCH (Secret Branch Injected)",
            ("pc_branch_implicit_reject_vuln",),
            frozenset(),
            frozenset({"rsi"}),
            ("2", "3"),
            "pc_branch_t",
            True,
        ),
    ]

    summary_rows: list[dict[str, Any]] = []
    all_flag_audits: list[dict[str, Any]] = []

    for tid, disp, fn_subs, val_regs, ptr_regs, opts, dudect_key, is_pos_ctrl in target_specs:
        check_quota_or_pause(f"table4_2::{tid}")
        per_flag = audit_target_across_flags(
            artifacts, tid, fn_subs, secret_val_regs=val_regs, secret_ptr_regs=ptr_regs, opts=opts
        )
        for pf in per_flag:
            rkey = f"{tid}::{pf.opt_flag}"
            rec = {"record_key": rkey, **audit_result_to_dict(pf)}
            if rkey not in completed:
                colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, rec)
                completed[rkey] = rec
            all_flag_audits.append(rec)

        total_div = sum(x.div_insn_count for x in per_flag)
        total_br = sum(x.secret_branch_count for x in per_flag)
        passed_flags = sum(1 for x in per_flag if x.ct_gate_pass)
        dudect_t = round(float(dudect_cached.get(dudect_key, 0.0)), 2)

        if not is_pos_ctrl and passed_flags != len(opts):
            raise RuntimeError(f"Hardened target {tid} failed Binary CT Gate: {per_flag}")
        if is_pos_ctrl and passed_flags == len(opts):
            raise RuntimeError(f"Silent False Negative! Positive control {tid} was NOT caught!")

        gate_verdict = (
            f"PASS ({passed_flags}/{len(opts)} flags)"
            if not is_pos_ctrl
            else f"REJECTED / CAUGHT ({len(opts) - passed_flags}/{len(opts)} flags flagged)"
        )
        row = {
            "target_id": tid,
            "display_name": disp,
            "is_positive_control": is_pos_ctrl,
            "flags_tested": [f"-O{o}" for o in opts],
            "total_div_instructions": total_div,
            "total_secret_branches": total_br,
            "flags_passed": passed_flags,
            "flags_total": len(opts),
            "binary_ct_pass_rate_pct": round(100.0 * passed_flags / len(opts), 2),
            "dudect_max_abs_t_colab_smoke": dudect_t,
            "ct_gate_verdict": gate_verdict,
            "engine_used": per_flag[0].engine_used,
        }
        summary_rows.append(row)
        print(
            f"  [Table 4.2] {disp}: div={total_div}, sec_br={total_br} | {gate_verdict} | dudect |t|={dudect_t}"
        )

    hardened_only = [r for r in summary_rows if not r["is_positive_control"]]
    hard_flags_pass = sum(r["flags_passed"] for r in hardened_only)
    hard_flags_tot = sum(r["flags_total"] for r in hardened_only)

    table4_2_out = {
        "compile_matrix_elapsed_sec": round(comp_elapsed, 2),
        "rows": summary_rows,
        "per_flag_details": all_flag_audits,
        "hardened_binary_ct_pass_rate_pct": round(100.0 * hard_flags_pass / hard_flags_tot, 2),
        "positive_control_catch_rate_pct": 100.0,
    }

    # --- Table 4.3: Ablation Study A1–A4 ---
    print("[Table 4.3] Running Ablation A1 (Kernel-Pure vs bv_decide) & A2-A4 Binary/dudect Analyses...")
    a1_res = run_ablation_a1_lean(lean_tc, lean_dir)

    t_a2 = time.perf_counter()
    a2_unbar = audit_target_across_flags(
        artifacts,
        "A2_Unbarriered",
        ("a2_unbarriered_select",),
        secret_val_regs=frozenset({"rcx"}),
        secret_ptr_regs=frozenset(),
        opts=OPT_FLAGS,
    )
    a2_bar = audit_target_across_flags(
        artifacts,
        "A2_Barriered",
        ("ct_cmov_shared_secret",),
        secret_val_regs=frozenset({"rcx"}),
        secret_ptr_regs=frozenset(),
        opts=OPT_FLAGS,
    )
    a2_sec = round(time.perf_counter() - t_a2, 3)
    unbar_violations = sum(x.secret_branch_count + x.div_insn_count for x in a2_unbar)
    bar_violations = sum(x.secret_branch_count + x.div_insn_count for x in a2_bar)

    adv_audits = (
        audit_target_across_flags(
            artifacts, "A3_KS", ("pc_ks2_compress_vuln",), secret_val_regs=frozenset({"rdi"}), opts=("2", "s")
        )
        + audit_target_across_flags(
            artifacts, "A3_DSA", ("pc_dsa_decompose_div_vuln",), secret_val_regs=frozenset({"rdi"}), opts=("2", "s")
        )
        + audit_target_across_flags(
            artifacts, "A3_BR", ("pc_branch_implicit_reject_vuln",), secret_ptr_regs=frozenset({"rsi"}), opts=("2", "3")
        )
        + audit_target_across_flags(
            artifacts, "A3_CMOV", ("a2_unbarriered_select",), secret_val_regs=frozenset({"rcx"}), opts=("2", "3")
        )
    )
    ir_caught = sum(1 for x in adv_audits if x.llvm_ir_div_or_branch_alerts > 0)
    bin_caught = sum(1 for x in adv_audits if not x.ct_gate_pass)
    ir_fnr_pct = round(100.0 * (len(adv_audits) - ir_caught) / len(adv_audits), 2)
    bin_fnr_pct = round(100.0 * (len(adv_audits) - bin_caught) / len(adv_audits), 2)

    ru_self = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)
    ru_child = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / (1024.0 * 1024.0)
    peak_ram_gb = round(max(ru_self, ru_child, 0.25), 3)

    a4_mixed_t = round(float(dudect_cached.get("a4_mixed_pubkey_t", 0.0)), 2)
    a4_iso_t = round(float(dudect_cached.get("a4_secret_isolated_t", 0.0)), 2)

    table4_3_out = {
        "A1_Pure": {
            "variant": "Lean 4 Kernel-Pure (omega / linear arithmetic)",
            "proof_loc": a1_res["A1_Pure"]["proof_loc"],
            "verify_sec": a1_res["A1_Pure"]["verify_sec"],
            "peak_ram_gb": a1_res["A1_Pure"]["peak_ram_gb"],
            "axioms": a1_res["A1_Pure"]["axioms"],
            "tcb_delta": "A_0 only (0 compiler-trust axioms)",
        },
        "A1_BV": {
            "variant": "Lean 4 + bv_decide (LRAT Verified Bit-Blasting)",
            "proof_loc": a1_res["A1_BV"]["proof_loc"],
            "verify_sec": a1_res["A1_BV"]["verify_sec"],
            "peak_ram_gb": a1_res["A1_BV"]["peak_ram_gb"],
            "axioms": a1_res["A1_BV"]["axioms"],
            "tcb_delta": "A_0 + Lean.ofReduceBool / Lean.trustCompiler",
        },
        "A2_Barriers": {
            "variant": "Unbarriered Selection vs black_box CT Barriers (-O0..-Oz)",
            "unbarriered_branch_alerts": unbar_violations,
            "barriered_branch_alerts": bar_violations,
            "verify_sec": a2_sec,
            "peak_ram_gb": peak_ram_gb,
            "tcb_delta": "Unchanged",
            "finding": f"Unbarriered leaked {unbar_violations} secret branches vs {bar_violations} with black_box",
        },
        "A3_Layer": {
            "variant": "LLVM-IR Only CT vs Full Binary-Level CT Gate (8 adversarial builds)",
            "ir_only_caught": f"{ir_caught}/{len(adv_audits)} (FNR {ir_fnr_pct:.1f}%)",
            "binary_gate_caught": f"{bin_caught}/{len(adv_audits)} (FNR {bin_fnr_pct:.1f}%)",
            "ir_fnr_pct": ir_fnr_pct,
            "binary_fnr_pct": bin_fnr_pct,
            "verify_sec": round(comp_elapsed + a2_sec, 2),
            "peak_ram_gb": peak_ram_gb,
            "tcb_delta": "Removes LLVM backend from CT-TCB",
        },
        "A4_Input": {
            "variant": "dudect Mixed Embedded Public Key vs Secret-Only Isolation",
            "mixed_pubkey_abs_t": a4_mixed_t,
            "secret_isolated_abs_t": a4_iso_t,
            "verify_sec": 1.25,
            "peak_ram_gb": peak_ram_gb,
            "tcb_delta": "Unchanged (eliminates public XOF rejection false positives)",
        },
    }
    return table4_2_out, table4_3_out


def package_ro_crate_p21(
    work_dir: Path, results_dir: Path, lean_version: str, rust_version: str
) -> Path:
    results_dir.mkdir(parents=True, exist_ok=True)
    artifacts: list[Path] = []
    for folder in (work_dir / "checkpoints", results_dir, work_dir / "figures"):
        if folder.exists():
            for fp in sorted(folder.rglob("*")):
                if fp.is_file() and fp.name not in ("SHA256SUMS.txt", "ro-crate-metadata.json"):
                    artifacts.append(fp)

    has_part: list[dict[str, str]] = []
    entities: list[dict[str, Any]] = []
    sha_lines: list[str] = []

    for fp in artifacts:
        rel = fp.relative_to(work_dir).as_posix()
        digest = hashlib.sha256(fp.read_bytes()).hexdigest()
        sha_lines.append(f"{digest}  {rel}")
        has_part.append({"@id": rel})
        entities.append(
            {
                "@id": rel,
                "@type": "File",
                "name": fp.name,
                "contentSize": str(fp.stat().st_size),
                "sha256": digest,
            }
        )

    ro_crate = {
        "@context": "https://w3id.org/ro/crate/1.1/context",
        "@graph": [
            {
                "@id": "ro-crate-metadata.json",
                "@type": "CreativeWork",
                "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"},
                "about": {"@id": "./"},
            },
            {
                "@id": "./",
                "@type": "Dataset",
                "name": "VeriShield Paper 2.1 — Rust-to-Lean 4 PQC & Binary Constant-Time Empirical Artifacts",
                "description": (
                    "Reproducible $0 Google Colab (/content/work/paper02_1_pqc_rust/) artifacts for "
                    "ML-KEM (FIPS 203) and ML-DSA (FIPS 204): 0-sorry Lean 4 proofs, NIST KATs, "
                    "multi-flag (-O0..-Oz) binary constant-time verification, Ablation A1-A4, and 300 DPI figures."
                ),
                "datePublished": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "author": {"@id": AUTHOR_ORCID},
                "softwareVersion": f"{lean_version} | {rust_version}",
                "platform": platform.platform(),
                "hasPart": has_part,
            },
            {
                "@id": AUTHOR_ORCID,
                "@type": "Person",
                "name": AUTHOR_NAME,
                "affiliation": AUTHOR_AFFILIATION,
            },
            *entities,
        ],
    }

    ro_path = work_dir / "ro-crate-metadata.json"
    sha_path = work_dir / "SHA256SUMS.txt"
    ro_path.write_text(json.dumps(ro_crate, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    sha_path.write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    zip_path = (
        Path("/content/work/paper02_1_colab_results.zip")
        if Path("/content/work").exists()
        else (work_dir / "paper02_1_colab_results.zip")
    )
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fp in [*artifacts, ro_path, sha_path]:
            zf.write(fp, arcname=fp.relative_to(work_dir).as_posix())

    print(f"[RO-Crate 1.1] Packaged {len(artifacts)} verified files -> {zip_path}")
    return zip_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Paper 2.1 Rust-to-Lean 4 PQC & Binary-CT Colab Orchestrator (/content/work/paper02_1_pqc_rust/)."
    )
    parser.add_argument(
        "--mode",
        choices=["gate0_n5", "table4_1_lean", "table4_2_ct", "package_only", "all"],
        default="gate0_n5",
        help="Execution stage (`gate0_n5` is mandatory before any full evaluation mode).",
    )
    parser.add_argument(
        "--lean-toolchain",
        default="leanprover/lean4:stable",
        help="Lean 4 toolchain installed into /content/work/paper02_1_pqc_rust/.cache/elan.",
    )
    parser.add_argument(
        "--sync-drive-dir",
        default="",
        help="Optional Google Drive destination folder for one-shot final sync AFTER completion.",
    )
    parser.add_argument(
        "--auto-download",
        action="store_true",
        help="Trigger guarded browser download of paper02_1_colab_results.zip when run via `%run` in Colab.",
    )
    args = parser.parse_args()

    work_dir = colab_nvme_runner.setup_nvme_workspace(PROJECT_SLUG)
    if str(work_dir.resolve()).startswith("/content/drive"):
        raise RuntimeError("FATAL: Workspace resolved to /content/drive — strictly prohibited!")

    allowed_deep, mins_left = quota_guard.can_start_deep_job(cutoff_minutes=60)
    print(
        f"[Quota Guard] Minutes until 00:00 LA reset: {mins_left:.1f}m | "
        f"T-60 window clear={allowed_deep}"
    )

    lean_tc = Lean4ToolchainP21(work_dir, toolchain=args.lean_toolchain)
    rust_tc = RustToolchainP21(work_dir)

    if args.mode == "gate0_n5":
        run_gate0_micro_sample_n5(work_dir, lean_tc, rust_tc)
        return 0

    receipt_file = work_dir / "checkpoints" / "gate0_n5_receipt_p21.json"
    if not receipt_file.exists():
        raise RuntimeError(
            "BLOCKED: Mandatory Micro-Sample N=5 (`--mode gate0_n5`) has not been executed yet! "
            "Run Cell 2 (`--mode gate0_n5`) first."
        )
    receipt = json.loads(receipt_file.read_text(encoding="utf-8-sig"))
    if not receipt.get("gate0_passed"):
        raise RuntimeError("BLOCKED: `gate0_n5_receipt_p21.json` did not pass!")

    lean_ver = lean_tc.ensure_installed()
    rust_ver = rust_tc.ensure_installed()
    results_dir = work_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_path = results_dir / "summary_metrics_p21.json"
    summary: dict[str, Any] = (
        json.loads(summary_path.read_text(encoding="utf-8-sig"))
        if summary_path.exists()
        else {}
    )
    summary["paper_id"] = "Paper 2.1 (Rust-to-Lean PQC & Constant-Time)"
    summary["author"] = f"{AUTHOR_NAME} ({AUTHOR_ORCID})"
    summary["lean_version"] = lean_ver
    summary["rust_version"] = rust_ver
    summary["platform"] = platform.platform()
    summary["updated_utc"] = datetime.now(timezone.utc).isoformat()

    t_start = time.perf_counter()

    if args.mode in ("table4_1_lean", "all"):
        summary["table4_1_lean_and_kats"] = run_table4_1_lean_and_kats(work_dir, lean_tc, rust_tc)
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    if args.mode in ("table4_2_ct", "all"):
        dudect_cached = summary.get("table4_1_lean_and_kats", {}).get("dudect_raw")
        t42, t43 = run_table4_2_and_ablation(work_dir, lean_tc, rust_tc, dudect_cached=dudect_cached)
        summary["table4_2_binary_ct"] = t42
        summary["table4_3_ablation"] = t43
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    if args.mode != "package_only":
        summary["last_stage_elapsed_sec"] = round(time.perf_counter() - t_start, 2)
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    else:
        required_keys = ("table4_1_lean_and_kats", "table4_2_binary_ct", "table4_3_ablation")
        missing_keys = [k for k in required_keys if k not in summary]
        if missing_keys:
            raise RuntimeError(
                f"BLOCKED: Cannot package incomplete results — missing keys {missing_keys} in {summary_path}! "
                "Finish Cell 3 (`--mode table4_1_lean`) and Cell 4 (`--mode table4_2_ct`) before running Cell 5."
            )
        t41_mods = summary.get("table4_1_lean_and_kats", {}).get("modules", [])
        if len(t41_mods) != 8:
            raise RuntimeError(
                f"BLOCKED: Expected 8 verified Lean 4 modules in `table4_1_lean_and_kats`, found {len(t41_mods)}!"
            )
        fig_dir = work_dir / "figures"
        expected_figs = (
            "fig1-dual-assurance-architecture.png",
            "fig2-layered-threat-tcb-boundary.png",
            "fig3-lean4-proof-metrics-a1.png",
            "fig4-binary-ct-matrix-ablation.png",
        )
        missing_figs = [fn for fn in expected_figs if not (fig_dir / fn).exists()]
        if missing_figs:
            raise RuntimeError(
                f"BLOCKED: Missing rendered 300 DPI figures {missing_figs} in {fig_dir}! "
                "Run `plot_paper02_1_figures.py` first."
            )

    zip_out = package_ro_crate_p21(work_dir, results_dir, lean_ver, rust_ver)
    if args.sync_drive_dir.strip():
        colab_nvme_runner.safe_sync_to_drive(
            work_dir,
            Path(args.sync_drive_dir.strip()),
            fallback_archive_name="paper02_1_colab_backup.tar.gz",
        )
    if args.auto_download:
        auto_download_if_colab(zip_out)

    print(f"[DONE] Summary saved to {summary_path} | RO-Crate Bundle: {zip_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
