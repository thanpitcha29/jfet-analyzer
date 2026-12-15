# jfet-analyzer

โปรเจกต์รายบุคคล (Lab 05 — ENG29 2121) สำหรับวิเคราะห์ **N-channel JFET** แบบ DC:
- **Transfer characteristic** ด้วยสมการ Shockley
- **Self-bias Q-point** (DC) พร้อมตรวจช่วงการทำงาน

> Scope: N-channel JFET 1 ชนิด, DC เท่านั้น (Shockley model) — ไม่มี AC, transient, MOSFET, GUI, เว็บ หรือ ngspice

## โครงสร้าง

```text
jfet-analyzer/
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── jfet_model.py      # transfer current and curve samples
│   ├── self_bias.py       # Q-point and operating-region checks
│   └── main.py            # CLI entry point
├── docs/
│   ├── ideas.md           # own brainstorm + AI review
│   ├── design.md          # requirements, acceptance, data flow
│   └── validation.md      # manual reference comparison (>= 4 cases)
└── outputs/
    └── .gitkeep
```

## Requirements

- Python 3.10+ (`python --version` หรือ `python3 --version`)
- `matplotlib` (สำหรับพล็อตกราฟ)

ติดตั้ง:

```bash
python -m pip install -r requirements.txt
```

## วิธีรัน

รันจากโฟลเดอร์โปรเจกต์ (`jfet-analyzer/`):

### 1) Transfer curve (พล็อต ID-VGS)

```bash
python src/main.py transfer --idss 10 --vp -4 --vgs-min -4 --vgs-max 0 --points 41 --out outputs/transfer.png
```

- `--idss` หน่วย **mA**
- `--vp` หน่วย **V** (N-channel ต้องเป็นค่าลบ)
- `--vgs-min/--vgs-max` หน่วย **V**
- ผลลัพธ์: ตารางตัวอย่างทาง stdout และไฟล์กราฟที่ `outputs/transfer.png`

### 2) Self-bias Q-point

```bash
python src/main.py self-bias --vdd 16 --rd 2 --rs 1 --idss 10 --vp -4
```

- `--vdd` หน่วย **V**
- `--rd`, `--rs` หน่วย **kΩ**
- `--idss` หน่วย **mA**, `--vp` หน่วย **V** (ลบ)

โปรแกรมแสดง `IDQ (mA)`, `VGSQ (V)`, `VDSQ (V)` และสถานะการทำงาน (saturation/cutoff/model warning)

## ตัวอย่าง Input / Output (อ้างอิง)

Input (self-bias): `VDD=16 V, RD=2 kΩ, RS=1 kΩ, IDSS=10 mA, VP=-4 V`

Output ที่คาดหมาย (ตรวจด้วยมือ/เครื่องคิดเลข):
- `VGSQ ≈ -2.15 V`
- `IDQ ≈ 2.15 mA`
- `VDSQ ≈ 9.56 V`
- สถานะ: saturation (`VDS >= VGS - VP`)

> หมายเหตุ: ค่าจริงขึ้นกับการปัดทศนิยมและวิธีแก้สมการ — ให้บันทึกค่าที่โปรแกรมรันจริงและค่าตรวจมือใน `docs/validation.md`

## สมการที่ใช้ (Shockley, N-channel)

- `ID = IDSS * (1 - VGS/VP)^2` สำหรับ `VP <= VGS <= 0`
- `VGS <= VP` → cutoff (`ID ≈ 0`)
- `VGS > 0` → นอกขอบเขตโมเดลของ Lab นี้
- Self-bias: `VG = 0` (ผ่าน RG), `IG ≈ 0`, `VGS = -ID*RS`, `VDS = VDD - ID*(RD + RS)`
- เงื่อนไข saturation (N-JFET): `VDS >= VGS - VP`

## ข้อจำกัด

- แบบจำลอง DC Shockley อย่างง่าย (ไม่รวม temperature effect, breakdown, parasitic, AC gain)
- ไม่รับ `VGS > 0` และไม่รับพารามิเตอร์ที่ไม่สมเหตุผล (เช่น IDSS <= 0, VP >= 0, R < 0)
- ถ้าผลลัพธ์อยู่นอกช่วงที่โมเดลเชื่อถือได้ โปรแกรมจะแสดง warning แทนการอ้างว่าเป็น Q-point ที่ถูกต้อง

## Evidence

- แนวคิด/รีวิว AI: `docs/ideas.md`
- สเปก/diagram/decision: `docs/design.md`
- การตรวจผล (>= 4 cases): `docs/validation.md`
- กราฟ/ผลรัน: `outputs/`
