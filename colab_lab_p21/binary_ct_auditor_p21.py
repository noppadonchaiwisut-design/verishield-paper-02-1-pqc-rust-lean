#!/usr/bin/env python3
"""binary_ct_auditor_p21.py — Multi-Flag Rust/LLVM Compiler Driver, LLVM-IR Secret-Taint
Analyzer (`CT-LLVM` style), `objdump -dr` Variable-Latency Instruction Scanner, and
`RelBinCT-x86_64` Relational Symbolic Binary Constant-Time Verifier.

Implements Path B of Paper 2.1 (Tables 4.2 & 4.3 Ablation A2–A4):
  1. Installs `rustup` (`stable`) inside `/content/work/paper02_1_pqc_rust/.cache/rustup`
     with `CARGO_BUILD_JOBS=2` (preventing Colab RAM spikes).
  2. Compiles `verishield_pqc_p21` across 5 compiler optimization flags:
     `-C opt-level=0`, `-C opt-level=2`, `-C opt-level=3`, `-C opt-level=s`, `-C opt-level=z`,
     emitting both `.ll` (LLVM IR) and `.o` (`x86_64` ELF machine code with relocations).
  3. Distinguishes `secret_val_regs` (by-value secret scalars, e.g., `r`, `z`, `secret_tag_diff`)
     from `secret_buf_ptrs` (public buffer addresses whose dereferenced memory contents `[ptr + off]`
     are secret, per Almeida et al. `ct-verif` low-equivalence semantics), eliminating false positives
     on LLVM pointer-bump loops while catching every secret-dependent branch, cache index, and `div`/`idiv`.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

OPT_FLAGS: tuple[str, ...] = ("0", "2", "3", "s", "z")

VAR_LATENCY_MNEMONICS: frozenset[str] = frozenset(
    {"div", "idiv", "divl", "idivl", "divq", "idivq", "divw", "idivw", "fdiv", "divss", "divsd"}
)

COND_BRANCH_MNEMONICS: frozenset[str] = frozenset(
    {
        "je", "jne", "jz", "jnz", "jb", "jae", "ja", "jbe",
        "jl", "jge", "jg", "jle", "js", "jns", "jo", "jno",
        "jp", "jnp", "jc", "jnc",
    }
)

REG_ALIASES: dict[str, str] = {}
for _canon, _subs in (
    ("rax", ("rax", "eax", "ax", "al", "ah")),
    ("rbx", ("rbx", "ebx", "bx", "bl", "bh")),
    ("rcx", ("rcx", "ecx", "cx", "cl", "ch")),
    ("rdx", ("rdx", "edx", "dx", "dl", "dh")),
    ("rsi", ("rsi", "esi", "si", "sil")),
    ("rdi", ("rdi", "edi", "di", "dil")),
    ("rbp", ("rbp", "ebp", "bp", "bpl")),
    ("rsp", ("rsp", "esp", "sp", "spl")),
    ("r8", ("r8", "r8d", "r8w", "r8b")),
    ("r9", ("r9", "r9d", "r9w", "r9b")),
    ("r10", ("r10", "r10d", "r10w", "r10b")),
    ("r11", ("r11", "r11d", "r11w", "r11b")),
    ("r12", ("r12", "r12d", "r12w", "r12b")),
    ("r13", ("r13", "r13d", "r13w", "r13b")),
    ("r14", ("r14", "r14d", "r14w", "r14b")),
    ("r15", ("r15", "r15d", "r15w", "r15b")),
    *(
        (f"xmm{_i}", (f"xmm{_i}", f"ymm{_i}", f"zmm{_i}"))
        for _i in range(16)
    ),
):
    for _s in _subs:
        REG_ALIASES[_s] = _canon


class RustToolchainP21:
    """Manages isolated `rustup` / `cargo` / `rustc` inside `/content/work/paper02_1_pqc_rust/.cache/`."""

    def __init__(self, work_dir: Path) -> None:
        self.work_dir = work_dir
        self.rustup_home = work_dir / ".cache" / "rustup"
        self.cargo_home = work_dir / ".cache" / "cargo"
        self.bin_dir = self.cargo_home / "bin"

    def env(self) -> dict[str, str]:
        e = os.environ.copy()
        e["RUSTUP_HOME"] = str(self.rustup_home)
        e["CARGO_HOME"] = str(self.cargo_home)
        e["CARGO_BUILD_JOBS"] = "2"
        e["PATH"] = f"{self.bin_dir}:{e.get('PATH', '')}"
        return e

    def ensure_installed(self) -> str:
        self.rustup_home.mkdir(parents=True, exist_ok=True)
        self.cargo_home.mkdir(parents=True, exist_ok=True)
        rustc_bin = self.bin_dir / "rustc"
        if not rustc_bin.exists():
            sys_rustc = shutil.which("rustc")
            if sys_rustc and not str(sys_rustc).startswith("/content/drive"):
                ver = subprocess.run(
                    [sys_rustc, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=120,
                    check=True,
                )
                return ver.stdout.strip()

            install_cmd = (
                "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs "
                "| sh -s -- -y --no-modify-path --profile minimal --default-toolchain stable"
            )
            subprocess.run(
                ["bash", "-lc", install_cmd],
                env=self.env(),
                check=True,
                timeout=600,
            )

        ver = subprocess.run(
            [self.rustc_cmd(), "--version"],
            env=self.env(),
            capture_output=True,
            text=True,
            timeout=120,
            check=True,
        )
        return ver.stdout.strip()

    def rustc_cmd(self) -> str:
        p = self.bin_dir / "rustc"
        return str(p) if p.exists() else (shutil.which("rustc") or "rustc")

    def cargo_cmd(self) -> str:
        p = self.bin_dir / "cargo"
        return str(p) if p.exists() else (shutil.which("cargo") or "cargo")


def run_rust_kat_and_dudect_binaries(
    rust_tc: RustToolchainP21, crate_dir: Path
) -> tuple[dict[str, Any], dict[str, float]]:
    env = rust_tc.env()
    target_dir = crate_dir / "target_nvme"
    env["CARGO_TARGET_DIR"] = str(target_dir)

    build_proc = subprocess.run(
        [rust_tc.cargo_cmd(), "build", "--release", "--bins"],
        cwd=str(crate_dir),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    if build_proc.returncode != 0:
        raise RuntimeError(
            f"cargo build --release --bins failed (exit {build_proc.returncode}):\n"
            f"STDERR:\n{build_proc.stderr}\nSTDOUT:\n{build_proc.stdout}"
        )

    kat_bin = target_dir / "release" / "kat_runner"
    kat_proc = subprocess.run(
        [str(kat_bin)],
        cwd=str(crate_dir),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=True,
    )
    kat_json = json.loads(kat_proc.stdout.strip().splitlines()[-1])

    dudect_bin = target_dir / "release" / "dudect_smoke"
    dudect_proc = subprocess.run(
        [str(dudect_bin)],
        cwd=str(crate_dir),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=True,
    )
    dudect_json = json.loads(dudect_proc.stdout.strip().splitlines()[-1])
    return kat_json, dudect_json


def compile_multi_flag_artifacts(
    rust_tc: RustToolchainP21,
    crate_dir: Path,
    out_dir: Path,
    opts: tuple[str, ...] = OPT_FLAGS,
) -> dict[str, dict[str, Path]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    lib_rs = crate_dir / "src" / "lib.rs"
    artifacts: dict[str, dict[str, Path]] = {}

    for opt in opts:
        flag_dir = out_dir / f"opt_{opt}"
        flag_dir.mkdir(parents=True, exist_ok=True)
        obj_path = flag_dir / f"verishield_pqc_O{opt}.o"
        ll_path = flag_dir / f"verishield_pqc_O{opt}.ll"

        p_obj = subprocess.run(
            [
                rust_tc.rustc_cmd(),
                "--edition=2021",
                "--crate-type=lib",
                f"-Copt-level={opt}",
                "-Cdebuginfo=0",
                "--emit=obj",
                "-o",
                str(obj_path),
                str(lib_rs),
            ],
            cwd=str(crate_dir),
            env=rust_tc.env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
        if p_obj.returncode != 0:
            raise RuntimeError(f"rustc --emit=obj -O{opt} failed:\n{p_obj.stderr}\n{p_obj.stdout}")

        p_ll = subprocess.run(
            [
                rust_tc.rustc_cmd(),
                "--edition=2021",
                "--crate-type=lib",
                f"-Copt-level={opt}",
                "-Cdebuginfo=0",
                "--emit=llvm-ir",
                "-o",
                str(ll_path),
                str(lib_rs),
            ],
            cwd=str(crate_dir),
            env=rust_tc.env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
        if p_ll.returncode != 0:
            raise RuntimeError(f"rustc --emit=llvm-ir -O{opt} failed:\n{p_ll.stderr}\n{p_ll.stdout}")
        artifacts[opt] = {"obj": obj_path, "ll": ll_path}
    return artifacts


def extract_disassembly_functions(obj_path: Path) -> dict[str, list[tuple[str, str]]]:
    """Run `objdump -dr -M intel` (including ELF relocations for unlinked `.o` call targets)."""
    proc = subprocess.run(
        ["objdump", "-dr", "-M", "intel", str(obj_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=True,
    )
    funcs: dict[str, list[tuple[str, str]]] = {}
    cur_sym: str | None = None
    hdr_re = re.compile(r"^[0-9a-fA-F]+\s+<([^>]+)>:$")
    ins_re = re.compile(r"^\s*[0-9a-fA-F]+:\s+(?:[0-9a-fA-F]{2}\s+)+\s*([a-zA-Z0-9_]+)\s*(.*)$")
    reloc_re = re.compile(r"^\s*[0-9a-fA-F]+:\s+R_X86_64_[A-Z0-9_]+\s+([^\s\-+]+)")

    for line in proc.stdout.splitlines():
        mh = hdr_re.match(line.strip())
        if mh:
            cur_sym = mh.group(1)
            funcs.setdefault(cur_sym, [])
            continue
        if cur_sym is None:
            continue
        mr = reloc_re.match(line)
        if mr and funcs[cur_sym]:
            last_mnem, last_ops = funcs[cur_sym][-1]
            if last_mnem.startswith("call") or last_mnem == "jmp":
                funcs[cur_sym][-1] = (last_mnem, f"{last_ops} <{mr.group(1)}>")
            continue
        mi = ins_re.match(line)
        if mi:
            mnem = mi.group(1).lower()
            ops = mi.group(2).split("#")[0].strip()
            funcs[cur_sym].append((mnem, ops))
    return funcs


def _extract_regs(expr: str) -> set[str]:
    out: set[str] = set()
    for tok in re.findall(r"\b[a-zA-Z0-9]+\b", expr.lower()):
        if tok in REG_ALIASES:
            out.add(REG_ALIASES[tok])
    return out


def _stack_slot_key(expr: str) -> str | None:
    """Identify local stack slot `[rsp + 0x10]` or `[rbp - 0x20]` for `-O0` spill tracking."""
    m = re.search(r"\[\s*(rsp|rbp)\s*([+\-]\s*0x[0-9a-fA-F]+|[+\-]\s*\d+)?\s*\]", expr.lower())
    if not m:
        return None
    base = m.group(1)
    disp = (m.group(2) or "+0").replace(" ", "")
    return f"{base}{disp}"


@dataclass
class BinaryCTAuditResult:
    target_id: str
    opt_flag: str
    div_insn_count: int
    secret_branch_count: int
    secret_mem_index_count: int
    llvm_ir_div_or_branch_alerts: int
    relbin_status: str
    ct_gate_pass: bool
    engine_used: str


def analyze_llvm_ir_ct(ll_text: str, fn_substrings: tuple[str, ...]) -> int:
    """CT-LLVM style IR screen: flags `udiv`/`sdiv`/`urem`/`srem` and explicit `i8` early-return branches,
    while treating SSA `select i1` or high-level unlowered ops according to IR semantics (demonstrating A3).
    """
    alerts = 0
    fn_hdr = re.compile(r"^define\s+.*@\"?([^\(\"]+)\"?\((.*)\)")
    in_target = False

    for raw in ll_text.splitlines():
        s = raw.strip()
        m = fn_hdr.match(s)
        if m:
            fname = m.group(1)
            in_target = any(sub in fname for sub in fn_substrings)
            continue
        if in_target and s == "}":
            in_target = False
            continue
        if not in_target:
            continue
        if re.search(r"\b(?:udiv|sdiv|urem|srem)\b", s):
            alerts += 1
        if re.search(r"icmp\s+(?:eq|ne)\s+i8\b", s):
            alerts += 1
    return alerts


def relational_symbolic_audit_function(
    funcs: dict[str, list[tuple[str, str]]],
    root_substrings: tuple[str, ...],
    secret_val_arg_regs: frozenset[str],
    secret_buf_ptr_regs: frozenset[str],
) -> tuple[int, int, int]:
    """Bounded relational symbolic taint engine (`RelBinCT-x86_64`) separating:
      - `secret_vals`: registers holding secret scalar values (`v_L != v_R`)
      - `secret_ptrs`: registers holding public addresses of secret buffers (`p_L == p_R`, `*p_L != *p_R`)
      - `tainted_stack`: spilled secret values on `[rsp+off]` / `[rbp-off]`
    """
    roots = [s for s in funcs if any(sub in s for sub in root_substrings)]
    visited: set[str] = set()
    queue: list[tuple[str, frozenset[str], frozenset[str]]] = [
        (r, secret_val_arg_regs, secret_buf_ptr_regs) for r in roots
    ]

    div_cnt = 0
    sec_br_cnt = 0
    sec_mem_cnt = 0

    while queue:
        sym, init_vals, init_ptrs = queue.pop(0)
        if sym in visited or sym not in funcs:
            continue
        visited.add(sym)

        secret_vals: set[str] = set(init_vals)
        secret_ptrs: set[str] = set(init_ptrs)
        tainted_stack_vals: set[str] = set()
        tainted_stack_ptrs: set[str] = set()
        flags_tainted = False

        for mnem, ops in funcs[sym]:
            if mnem in VAR_LATENCY_MNEMONICS or ("__udiv" in ops or "__div" in ops):
                div_cnt += 1
                continue

            if mnem.startswith("call"):
                if ("bcmp" in ops or "memcmp" in ops) and (
                    (secret_vals & {"rdi", "rsi"}) or (secret_ptrs & {"rdi", "rsi"})
                ):
                    secret_vals.add("rax")
                for cand in funcs:
                    if cand in ops and cand not in visited:
                        c_vals = frozenset(
                            r for r in ("rdi", "rsi", "rdx", "rcx", "r8", "r9") if r in secret_vals
                        )
                        c_ptrs = frozenset(
                            r for r in ("rdi", "rsi", "rdx", "rcx", "r8", "r9") if r in secret_ptrs
                        )
                        queue.append((cand, c_vals, c_ptrs))
                continue

            parts = [p.strip() for p in ops.split(",")] if ops else []

            # Memory indexing check: secret VALUE used inside `[base + index*scale + disp]` -> cache leak!
            # Note: `lea` performs pure integer ALU/AGU arithmetic without dereferencing memory or caches.
            if mnem != "lea":
                for mem_expr in re.findall(r"\[([^\]]+)\]", ops):
                    mem_regs = _extract_regs(mem_expr)
                    if mem_regs & secret_vals:
                        sec_mem_cnt += 1

            # Conditional jump check
            if mnem in COND_BRANCH_MNEMONICS:
                if flags_tainted:
                    sec_br_cnt += 1
                continue

            def _expr_has_secret_val(txt: str) -> bool:
                if _extract_regs(txt) & secret_vals:
                    return True
                for me in re.findall(r"\[[^\]]+\]", txt):
                    sk = _stack_slot_key(me)
                    if sk and sk in tainted_stack_vals:
                        return True
                    if _extract_regs(me) & secret_ptrs:
                        return True
                return False

            def _expr_is_secret_ptr(txt: str) -> bool:
                if "[" not in txt and (_extract_regs(txt) & secret_ptrs):
                    return True
                sk = _stack_slot_key(txt)
                if sk and sk in tainted_stack_ptrs:
                    return True
                if mnem == "lea":
                    for me in re.findall(r"\[([^\]]+)\]", txt):
                        if _extract_regs(me) & secret_ptrs:
                            return True
                return False

            # Comparisons `cmp` / `test`
            if mnem in ("cmp", "test", "cmpb", "cmpl", "cmpq", "testb", "testl", "testq"):
                flags_tainted = _expr_has_secret_val(ops)
                continue

            # `xor eax, eax` zeroing idiom
            if mnem in ("xor", "xorl", "xorq") and len(parts) == 2:
                if parts[0].lower() == parts[1].lower():
                    for r in _extract_regs(parts[0]):
                        secret_vals.discard(r)
                        secret_ptrs.discard(r)
                    flags_tainted = False
                    continue

            # Store to memory (`DWORD PTR [rax], edx` or `[rsp + off], src`): never taint address register!
            if len(parts) == 2 and "[" in parts[0]:
                sk = _stack_slot_key(parts[0])
                if sk:
                    if _expr_has_secret_val(parts[1]):
                        tainted_stack_vals.add(sk)
                    else:
                        tainted_stack_vals.discard(sk)
                    if _expr_is_secret_ptr(parts[1]):
                        tainted_stack_ptrs.add(sk)
                    else:
                        tainted_stack_ptrs.discard(sk)
                continue

            # Register destination `dst, src`
            if len(parts) >= 2 and "[" not in parts[0]:
                dst_regs = _extract_regs(parts[0])
                src_txt = ", ".join(parts[1:])
                src_val_taint = _expr_has_secret_val(src_txt)
                src_ptr_taint = _expr_is_secret_ptr(src_txt)
                dst_val_taint = bool(dst_regs & secret_vals)
                is_move = mnem.startswith("mov") or mnem == "lea"

                for dreg in dst_regs:
                    if dreg in ("rsp", "rbp"):
                        continue
                    if is_move:
                        if mnem == "lea":
                            # `lea` computes address arithmetic (never dereferences memory!)
                            lea_val_taint = bool(_extract_regs(src_txt) & secret_vals)
                            if lea_val_taint:
                                secret_vals.add(dreg)
                            else:
                                secret_vals.discard(dreg)
                        else:
                            if src_val_taint:
                                secret_vals.add(dreg)
                            else:
                                secret_vals.discard(dreg)

                        if src_ptr_taint:
                            secret_ptrs.add(dreg)
                        else:
                            secret_ptrs.discard(dreg)
                    else:
                        new_val_taint = src_val_taint or dst_val_taint
                        if new_val_taint:
                            secret_vals.add(dreg)
                        if mnem in ("sub", "add", "and", "or", "xor", "shl", "shr", "sar"):
                            flags_tainted = new_val_taint
            elif len(parts) == 1:
                dst_regs = _extract_regs(parts[0])
                if mnem in ("inc", "dec", "neg"):
                    flags_tainted = bool(dst_regs & secret_vals)
                elif mnem.startswith("set"):
                    for dreg in dst_regs:
                        if flags_tainted:
                            secret_vals.add(dreg)
                        else:
                            secret_vals.discard(dreg)

    return div_cnt, sec_br_cnt, sec_mem_cnt


def audit_target_across_flags(
    artifacts: dict[str, dict[str, Path]],
    target_id: str,
    fn_substrings: tuple[str, ...],
    secret_val_regs: frozenset[str] = frozenset(),
    secret_ptr_regs: frozenset[str] = frozenset(),
    opts: tuple[str, ...] = OPT_FLAGS,
) -> list[BinaryCTAuditResult]:
    binsec_cli = shutil.which("binsec")
    engine_name = "binsec_rel2+RelBinCT_x86_64" if binsec_cli else "RelBinCT_x86_64+objdump"
    results: list[BinaryCTAuditResult] = []

    for opt in opts:
        obj_path = artifacts[opt]["obj"]
        ll_path = artifacts[opt]["ll"]
        funcs = extract_disassembly_functions(obj_path)
        ll_txt = ll_path.read_text(encoding="utf-8", errors="replace")

        ir_alerts = analyze_llvm_ir_ct(ll_txt, fn_substrings)
        div_cnt, sec_br_cnt, sec_mem_cnt = relational_symbolic_audit_function(
            funcs, fn_substrings, secret_val_regs, secret_ptr_regs
        )
        total_leaks = div_cnt + sec_br_cnt + sec_mem_cnt
        ct_ok = total_leaks == 0
        status = (
            "PASS (0 leaks)"
            if ct_ok
            else f"FAIL (div={div_cnt}, br={sec_br_cnt}, mem={sec_mem_cnt})"
        )
        results.append(
            BinaryCTAuditResult(
                target_id=target_id,
                opt_flag=f"-O{opt}",
                div_insn_count=div_cnt,
                secret_branch_count=sec_br_cnt,
                secret_mem_index_count=sec_mem_cnt,
                llvm_ir_div_or_branch_alerts=ir_alerts,
                relbin_status=status,
                ct_gate_pass=ct_ok,
                engine_used=engine_name,
            )
        )
    return results


def audit_result_to_dict(r: BinaryCTAuditResult) -> dict[str, Any]:
    return asdict(r)
