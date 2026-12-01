# โฟลเดอร์รับผลลัพธ์การทดลองจริงจาก Google Colab (`Paper 2.1 — results_p21/`)

- **สำหรับ:** `Paper 2.1 (Rust-to-Lean PQC & Constant-Time)` เท่านั้น (แยกขาดจากผลลัพธ์ของ `Paper 2.2`)
- **สถานะปัจจุบัน:** `Pending Colab Run` (ตามกฎเหล็กความซื่อสัตย์ทางวิชาการ ห้ามสร้างไฟล์ตัวเลขจำลองไว้ล่วงหน้า)
- **วิธีใช้งานหลังรัน `VeriShield_P2_1_RustLean_PQC.ipynb` จบครบ Cell 1–5:**
  1. นำไฟล์ `paper02_1_colab_results.zip` ที่ดาวน์โหลดจาก `/content/work/` มาแตกเข้าสู่โฟลเดอร์ `papers/paper-02-pqc-crypto/results_p21/` นี้
  2. ตรวจสอบความถูกต้องของแฮชใน `SHA256SUMS.txt` และ `ro-crate-metadata.json` (`RO-Crate 1.1`)
  3. ส่งต่อข้อมูลจริงจาก `results/summary_metrics_p21.json` และภาพ `300 DPI` ใน `figures/` ให้ `@02-paper-writer` ผสานเข้าต้นฉบับในก้าวที่ `4A/4B`
