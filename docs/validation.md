# Step 7 — Validation (>= 4 cases)

> บันทึก "ค่าที่รันจริง" + "ค่าตรวจมือ/อ้างอิง" + "สรุปผ่าน/ไม่ผ่าน".
> ห้ามใส่เฉพาะค่าที่คิดว่าอยากได้ — ต้องมาจากการรันจริง.

## วิธีตรวจ

- รันโปรแกรมด้วยคำสั่งใน `README.md`
- ตรวจมือด้วยสมการ Shockley / KVL (หรือเครื่องคิดเลข) แล้วเทียบ
- บันทึก tolerance ที่ยอมรับ (เช่น ต่างไม่เกิน 1e-3 mA หรือ 1%)

## ตารางผลตรวจ

| Case | Input | Expected (manual/reference) | Observed (program output) | Pass/Fail | หมายเหตุ |
|---|---|---|---|---|---|
| C1 transfer midpoint | IDSS=10 mA, VP=-4 V, VGS=-2 V | ID = 2.5 mA |  |  | Shockley |
| C2 transfer at VGS=0 | IDSS=10 mA, VP=-4 V, VGS=0 V | ID = 10 mA |  |  | boundary |
| C3 cutoff | IDSS=10 mA, VP=-4 V, VGS=-5 V (<=VP) | ID = 0 mA (cutoff) |  |  | outside active transfer |
| C4 self-bias Q-point | VDD=16 V, RD=2 kΩ, RS=1 kΩ, IDSS=10 mA, VP=-4 V | IDQ≈2.147 mA, VGSQ≈-2.147 V, VDS≈9.56 V, saturation |  |  | VDS >= VGS-VP |
| C5 invalid input (extra) | VP=+2 V | reject / error message |  |  | model invalid for N-JFET |

## รายละเอียดการคำนวณมือ (อย่างน้อย 1 case)

### Case C4 (ตัวอย่างที่ควรทำเอง)

1. สมการ Shockley: `ID = IDSS*(1 - VGS/VP)^2`
2. Self-bias: `VGS = -ID*RS`
3. แทนค่าและแก้หา `ID` ที่สอดคล้องกัน (quadratic/iteration)
4. หา `VDS = VDD - ID*(RD+RS)`
5. ตรวจ region: `VDS >= VGS - VP`

เขียนขั้นตอนที่คุณทำจริง:
- 

## สรุป

- ผ่าน: _/_
- ไม่ผ่าน: _/_
- ปัญหาที่พบ/ข้อจำกัด:
  - 

## Environment (กรอกตอนรันจริง)

- OS: 
- Python: 
- matplotlib: 
- คำสั่งที่ใช้รัน:
  - `python src/main.py transfer ...`
  - `python src/main.py self-bias ...`