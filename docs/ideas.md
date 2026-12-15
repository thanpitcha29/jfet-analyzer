# Step 1-2 — Ideas (Student first, then AI review)

> ส่วน "Before AI" คือแนวคิดที่ตั้งต้นก่อนใช้ AI ช่วยตรวจ/จัดรูปแบบเอกสาร
> ส่วน "AI Review" คือข้อเสนอที่ให้ AI ทบทวน แล้วผู้จัดทำตัดสินใจรับ/ไม่รับเอง

## Before AI

### 1) โปรแกรมนี้ทำอะไร (Problem / goal)
นักศึกษาวิศวกรรมไฟฟ้าต้องการเครื่องมือเล็ก ๆ สำหรับคำนวณและตรวจคำตอบของวงจร N-channel JFET แบบ DC โดยไม่ต้องวาดกราฟมือทุกครั้ง โปรแกรมนี้จะคำนวณค่า ID จากสมการ Shockley เพื่อวาด Transfer characteristic และแก้หาจุดทำงาน Q-point ของวงจร self-bias จากค่าที่ผู้ใช้ป้อน เพื่อช่วยเช็กว่าคำตอบอยู่ในช่วงที่โมเดลใช้ได้หรือไม่

### 2) ผู้ใช้และสถานการณ์ใช้งาน
- ผู้ใช้: นักศึกษาวิชา Engineering Electronics / ผู้ที่ทำโจทย์ JFET DC
- ใช้เมื่อ: ต้องการตรวจคำตอบการบ้านหรือทดลองเปลี่ยนค่า IDSS, VP, VDD, RD, RS แล้วดูผลทันที

### 3) Inputs ที่ต้องรับ

| Input | ความหมาย | หน่วย | ช่วงที่ยอมรับ |
|---|---|---:|---|
| IDSS | กระแสดีเทรนสูงสุดเมื่อ VGS=0 | mA | > 0 |
| VP (VGS(off)) | แรงดันปิด JFET | V | < 0 (N-channel) |
| VGS | แรงดัน gate-source | V | VP <= VGS <= 0 (ช่วง transfer) |
| VGS min/max | ช่วงสแกนกราฟ | V | <= 0 และ min <= max |
| VDD | แรงดันเลี้ยง | V | > 0 |
| RD | ตัวต้านทาน drain | kΩ | >= 0 |
| RS | ตัวต้านทาน source (self-bias) | kΩ | > 0 |

### 4) Outputs ที่ต้องแสดง
- ตาราง/กราฟ `ID (mA)` vs `VGS (V)` ของ transfer curve
- ค่า `IDQ (mA)`, `VGSQ (V)`, `VDS (V)` ของ self-bias
- สถานะ: `active/saturation`, `cutoff`, หรือ `model-warning/invalid`

### 5) ข้อจำกัดทางวงจร/โมเดล
- ใช้ N-channel JFET เท่านั้น และใช้สัญลักษณ์ `VP < 0`
- ใช้ Shockley model: `ID = IDSS*(1 - VGS/VP)^2` เฉพาะช่วง `VP <= VGS <= 0`
- Self-bias DC: `IG ~ 0`, `VGS = -ID*RS`, `VDS = VDD - ID*(RD+RS)`
- ถ้า `VDS < VGS - VP` จะไม่ถือว่าอยู่ใน saturation ที่ Shockley เชื่อถือได้

### 6) Minimum features (ทำวันนี้)
- [x] คำนวณ/พล็อต Transfer characteristic (ID vs VGS)
- [x] คำนวณ Self-bias Q-point (IDQ, VGSQ, VDS)
- [x] ตรวจ invalid input / cutoff / outside-model และแสดง warning

### 7) Out of scope (ไม่ทำ)
- ไม่ทำเว็บ/Flask/GUI
- ไม่ใช้ ngspice / MOSFET / AC transient
- ไม่ทำ P-channel และไม่ทำวงจร bias แบบอื่นนอกจาก self-bias

### 8) Success criteria แบบง่าย
- ค่าตัวอย่างที่คำนวณมือได้ตรงกับผลโปรแกรม
- กราฟมีแกนและหน่วยชัดเจน
- ใส่ค่าผิดแล้วโปรแกรมเตือน ไม่ให้ค่ามั่ว

---

## AI Review (หลังจากตั้งต้นแนวคิด)

### สิ่งที่ AI แนะนำ
1. แยกโมดูลเป็น `jfet_model.py` (สมการ) กับ `self_bias.py` (แก้ Q-point) เพื่อทดสอบง่าย
2. ทำ CLI ด้วย `argparse` มี 2 คำสั่งย่อย `transfer` และ `self-bias` เพื่อรันซ้ำได้ตาม README
3. เพิ่ม validation ชัดเจนสำหรับ `VP >= 0`, `IDSS <= 0`, `VGS > 0`, และกรณี `VDS < VGS - VP`

### คำถามที่ AI ถามกลับ
- จะรองรับ P-channel ด้วยไหม หรือ fix เป็น N-channel เพื่อให้สเปกชัด?
- จะให้ผู้ใช้ป้อนหน่วยเป็น mA/kΩ ตรง ๆ หรือแปลงจาก SI ภายใน?

### การตัดสินใจของฉัน (รับ/ไม่รับ)
| ข้อเสนอ AI | รับ/ไม่รับ | เหตุผลของฉัน |
|---|---|---|
| แยกโมดูล model/solver | รับ | ทำให้ตรวจสมการแต่ละส่วนได้และตรงกับ data flow ใน design |
| ใช้ CLI 2 คำสั่ง | รับ | รันง่าย ตรวจซ้ำได้ และไม่เกิน scope ของ Lab 05 |
| เพิ่ม validation/warning | รับ | กันคำตอบนอกช่วงโมเดล ซึ่งเป็นจุดที่โจทย์เน้น |
| รองรับ P-channel ด้วย | ไม่รับ | Lab ระบุ N-channel เท่านั้น และจะทำให้สัญลักษณ์/เงื่อนไขซับซ้อนเกิน PoC |
| ใช้หน่วย SI ภายในทั้งหมด | ไม่รับ (บางส่วน) | เลือกให้ input/output เป็น mA,kΩ,V ตามโจทย์ แต่ระบุในโค้ดว่า mA*kΩ = V เพื่อไม่สับสน |

### สิ่งที่ฉันปรับหลังรีวิว
- กำหนดให้โปรแกรมปฏิเสธ `VP >= 0` และ `VGS > 0`
- เพิ่มสถานะ `model-warning` เมื่อคำตอบเลขคณิตได้แต่ไม่อยู่ใน saturation
- ใส่ตัวอย่างคำสั่งรันใน README ให้ตรงกับไฟล์จริง (`src/main.py`)