# Step 7 — Validation (>= 4 cases)

บันทึกผลจากการรันโปรแกรมจริงเทียบกับการคำนวณมือ/สมการอ้างอิง

## วิธีตรวจ

- รันโปรแกรมด้วยคำสั่งใน `README.md`
- ตรวจมือด้วยสมการ Shockley / KVL (หรือเครื่องคิดเลข) แล้วเทียบ
- Tolerance ที่ยอมรับ: ต่างไม่เกิน `0.01 mA` หรือ `0.01 V` (จากการปัดทศนิยม)

## ตารางผลตรวจ

| Case | Input | Expected (manual/reference) | Observed (program output) | Pass/Fail | หมายเหตุ |
|---|---|---|---|---|---|
| C1 transfer midpoint | IDSS=10 mA, VP=-4 V, VGS=-2 V | ID = 2.5 mA | ID = 2.500000 mA, region=active | PASS | Shockley |
| C2 transfer at VGS=0 | IDSS=10 mA, VP=-4 V, VGS=0 V | ID = 10 mA | ID = 10.000000 mA, region=active | PASS | boundary |
| C3 cutoff | IDSS=10 mA, VP=-4 V, VGS=-5 V (<=VP) | ID = 0 mA (cutoff) | ID = 0.000000 mA, region=cutoff | PASS | outside active transfer |
| C4 self-bias Q-point | VDD=16 V, RD=2 kΩ, RS=1 kΩ, IDSS=10 mA, VP=-4 V | IDQ=2.1467 mA, VGSQ=-2.1467 V, VDS=9.560 V, saturation | IDQ=2.146700 mA, VGSQ=-2.146700 V, VDS=9.559899 V, Status=saturation | PASS | VDS >= VGS-VP |
| C5 invalid input (extra) | VP=+2 V, IDSS=10 mA, VGS=-1 V | reject / error message | `Input/model error: VP (VGS(off)) must be < 0 V for an N-channel JFET.` | PASS | model invalid for N-JFET |

## รายละเอียดการคำนวณมือ (C4)

1. Shockley: `ID = IDSS*(1 - VGS/VP)^2` = `10*(1 - VGS/(-4))^2 = 10*(1 + VGS/4)^2`
2. Self-bias: `VGS = -ID*RS = -ID*1`
3. แทน `VGS = -ID`: `ID = 10*(1 - ID/4)^2`
4. แก้สมการ: `ID/10 = (1 - ID/4)^2` -> `sqrt(ID/10)=1-ID/4` (รากที่ใช้ได้)
5. ได้ `IDQ = 2.1467 mA`, `VGSQ = -2.1467 V`
6. `VDS = VDD - IDQ*(RD+RS) = 16 - 2.1467*(3) = 9.5599 V`
7. ตรวจ region: `VGS - VP = -2.1467 - (-4) = 1.8533 V`; `VDS (9.5599) >= 1.8533` => saturation

## สรุป

- ผ่าน: 5/5
- ไม่ผ่าน: 0/5
- ปัญหาที่พบ/ข้อจำกัด:
  - การติดตั้ง `matplotlib` ใน venv ใช้เวลานานระหว่างรันครั้งแรก (แต่ติดตั้งสำเร็จและสร้างกราฟได้)
  - โมเดลเป็น DC Shockley อย่างง่าย ไม่ครอบคลุมผลกระทบอุณหภูมิ/พาราซิติก/AC

## Environment (รันจริง)

- OS: Windows (win32)
- Python: 3.12.7 (`.venv` ใน Default Project)
- matplotlib: 3.11.2
- คำสั่งที่ใช้รัน:
  - `python src/main.py transfer --idss 10 --vp -4 --vgs-min -4 --vgs-max 0 --points 41 --out outputs/transfer.png`
  - `python src/main.py self-bias --vdd 16 --rd 2 --rs 1 --idss 10 --vp -4`