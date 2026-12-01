# คู่มือปฏิบัติการทดลอง Google Colab งบ $0 (`Paper 2.1 — Rust-to-Lean 4 PQC & Binary-CT`)

> **ผู้วิจัยหลัก:** `นพดล ชัยวิสูตร (Noppadon Chaiwisut)` | `Independent Researcher, Thailand` | `ORCID: 0009-0005-2881-8458`  
> **มาตรฐานสมุดบันทึก (`1 Paper = 1 Notebook`):** `VeriShield_P2_1_RustLean_PQC.ipynb` (เก็บสำรองบน Drive ที่ `Colab Notebooks/VeriShield-Labs/`)  
> **การแยกขอบเขตคู่ขนาน (`Parallel Multi-Chat Isolation`):** โฟลเดอร์ `colab_lab_p21/` และ `results_p21/` แยกขาดจาก Paper 2.2 100% รันใน `/content/work/paper02_1_pqc_rust/` บน **Colab `CPU` Runtime (`$0`)** เพียงอย่างเดียว จึง **ไม่แย่งคิว `T4 GPU`** กับแชตอื่น

---

## 1. โครงสร้างชุดไฟล์ทดลอง (`papers/paper-02-pqc-crypto/colab_lab_p21/`)

| ไฟล์ | หน้าที่หลักและความเชื่อมโยงกับตารางใน Paper 2.1 |
| :--- | :--- |
| `pqc_rust_sources_p21.py` | สร้างเครต `verishield_pqc_p21` ด้วย Safe `no_std` Rust (`#![forbid(unsafe_code)]`) ครบ 8 โมดูลของ `ML-KEM-768` (FIPS 203) และ `ML-DSA-65` (FIPS 204), ชุดตัวควบคุมเชิงบวก (`PC-KS1/KS2`, `PC-DSA-DIV`, `PC-BRANCH`), ชุดทดสอบ `NIST KATs` + การตรวจครบทุกค่า `8,380,417` ของ `Decompose` และไบนารีวัดเวลา `dudect` |
| `lean4_pqc_proofs_p21.py` | ติดตั้ง `elan` Lean 4 บน `/content/work/paper02_1_pqc_rust/.cache/elan` (`timeout=600s`), สกัดโมเดลฟังก์ชัน `Result α` แบบ Aeneas พร้อมตรวจ Differential Equivalence (`Rust <-> Lean 4`), และพิสูจน์ 8 โมดูลด้วย `0 sorry` + `#print axioms` + `leanchecker --fresh` รวมถึง **Ablation A1** (`Kernel-Pure` vs `bv_decide`) สำหรับ **ตารางที่ 4.1 & 4.3** |
| `binary_ct_auditor_p21.py` | ติดตั้ง `rustup`/`rustc` (`CARGO_BUILD_JOBS=2`), คอมไพล์เมทริกซ์ 5 ธง (`-O0, -O2, -O3, -Os, -Oz`) ออกทั้ง `.ll` (LLVM IR) และ `.o` (`x86_64` ELF), ตรวจคำสั่งหาร `div`/`idiv` ด้วย `objdump -dr`, วิเคราะห์ `RelBinCT-x86_64` Relational Symbolic Taint และรัน **Ablation A2–A4** สำหรับ **ตารางที่ 4.2 & 4.3** |
| `run_p21_experiment.py` | ตัวควบคุมหลักบน `/content/work/paper02_1_pqc_rust/` บังคับด่าน `Gate 0: N=5`, ฝัง `quota_guard.py`, เขียน `.jsonl` พร้อม `flush() + os.fsync()`, และแพ็ก `RO-Crate 1.1` (`ro-crate-metadata.json`) + `SHA256SUMS.txt` พร้อม `auto_download_if_colab()` |
| `plot_paper02_1_figures.py` | วาดแผนภาพสถาปัตยกรรม (`Fig 1–2`) และกราฟผลรันจริง (`Fig 3–4`) ที่ความละเอียด `300 DPI` (`PNG`, `SVG`, `PDF`, กว้าง `2200+ px`, `DejaVu Sans`, `ylim(0, 128)` ไม่ทับตัวอักษร) จาก `summary_metrics_p21.json` เท่านั้น |
| `VeriShield_P2_1_RustLean_PQC.ipynb` | สมุดบันทึก Google Colab มาตรฐาน `1 Paper = 1 Notebook` (`Cell 1` ➔ `Cell 5`) |
| `pack_paper02_1_colab_bundle.ps1` | สคริปต์ PowerShell 5.1 รัน `scan_secrets.ps1` (`0 findings`) และแพ็ก `paper02_1_colab_lab_bundle.zip` แบบพาธ `/` สำหรับ Linux `unzip` |

---

## 2. วิธีรันบน Google Colab (`CPU` งบ `$0` — ใช้เวลารวม ~5–9 นาที)

1. **ไฟล์ Bundle พร้อมใช้งานทันทีที่:** `papers\paper-02-pqc-crypto\colab_lab_p21\paper02_1_colab_lab_bundle.zip` *(หากต้องการแพ็กใหม่ รัน `powershell -ExecutionPolicy Bypass -File .\papers\paper-02-pqc-crypto\colab_lab_p21\pack_paper02_1_colab_bundle.ps1`)*
2. **เปิด Google Colab (`Runtime -> Change runtime type -> CPU`):**
   - อัปโหลดสมุดบันทึก `VeriShield_P2_1_RustLean_PQC.ipynb` (และเก็บสำเนาใน Google Drive โฟลเดอร์ `Colab Notebooks/VeriShield-Labs/`)
   - อัปโหลดไฟล์ `paper02_1_colab_lab_bundle.zip` วางไว้ในแถบ **Files (`/content/`)** ด้านซ้าย
3. **กดรันตามลำดับทีละเซลล์:**
   - **`Cell 1`:** แตกไฟล์ลง `/content/work/src_p21`
   - **`Cell 2` (`Gate 0: N=5` — บังคับรันก่อนเสมอ):** ตรวจ `quota_guard.py`, ติดตั้ง Lean 4 & Rust ใน NVMe, และตรวจ `N=5` ให้ผ่าน `5/5`
   - **`Cell 3` (`Table 4.1`):** รันพิสูจน์ Lean 4 ครบ 8 โมดูล (`0 sorry`) + ทดสอบ NIST KATs & Exhaustive `8,380,417` `Decompose`
   - **`Cell 4` (`Table 4.2 & 4.3`):** คอมไพล์ 5 ธง `-O0..-Oz` + ตรวจ Binary CT + Positive Controls + Ablation `A1–A4` *(รอจนขึ้น `[DONE]` ก่อนรัน Cell 5)*
   - **`Cell 5` (`300 DPI Figs + RO-Crate 1.1`):** วาดกราฟ `Fig 1–4` (`300 DPI`) + สร้าง `RO-Crate 1.1` + ดาวน์โหลด `paper02_1_colab_results.zip` อัตโนมัติ
4. **นำผลลัพธ์กลับมาแตกใน `papers/paper-02-pqc-crypto/results_p21/`:** เพื่อส่งต่อให้ `@02-paper-writer` เติมช่อง `[PENDING COLAB / LEAN 4 RUN]` ในก้าวที่ `4A/4B` และ `@04-strict-qa-auditor` ตรวจในก้าวที่ `4C`
