# Step 3-4 — Design (Requirements, Contract, Diagram)

เอกสารนี้เชื่อมโจทย์ -> สเปก -> โค้ด -> การตรวจผล สำหรับโปรเจกต์ N-channel JFET (Lab 05)

## 1) Problem statement
นักศึกษาต้องการตรวจคำตอบวงจร N-channel JFET แบบ DC ได้อย่างรวดเร็วและตรวจสอบย้อนกลับได้ โปรแกรมนี้รับพารามิเตอร์ JFET และวงจร self-bias แล้วคำนวณ Transfer characteristic กับ Q-point พร้อมบอกสถานะว่าอยู่ในช่วงที่แบบจำลอง Shockley ใช้ได้หรือไม่

## 2) Scope

### In scope
- N-channel JFET เดี่ยว (DC)
- Transfer characteristic: `ID = IDSS * (1 - VGS/VP)^2`, ช่วง `VP <= VGS <= 0`
- Self-bias DC: `VGS = -ID*RS`, หา `IDQ, VGSQ, VDS, VGS` ที่สอดคล้องกัน
- ตรวจ invalid input, cutoff, และเงื่อนไข saturation แบบง่าย

### Out of scope
- AC small-signal, transient, frequency response
- MOSFET/BJT, multi-stage amplifier, GUI/web, SPICE

## 3) Functional Requirements (>= 3)

| ID | Requirement | หมายเหตุ/สูตร |
|---|---|---|
| FR-1 | โปรแกรมรับ `IDSS, VP` และคำนวณ/สร้างจุดกราฟ `ID-VGS` ในช่วงที่กำหนด | `VP <= VGS <= 0` |
| FR-2 | โปรแกรมรับ `VDD, RD, RS, IDSS, VP` แล้วคำนวณ self-bias Q-point | คืน `IDQ, VGSQ, VDS` |
| FR-3 | โปรแกรมตรวจความถูกต้องของ input และแจ้งกรณีนอกโมเดล | cutoff / invalid / warning |
| FR-4 | โปรแกรมพิมพ์ผลพร้อมหน่วยและสามารถบันทึกกราฟเป็นไฟล์ได้ | mA, V, kΩ, PNG |

## 4) Non-functional Requirements (>= 2)

| ID | Requirement | เกณฑ์ |
|---|---|---|
| NFR-1 | หน่วยชัดเจนและสม่ำเสมอ | แสดงหน่วย mA, V, kΩ ใน output/กราฟ |
| NFR-2 | รันซ้ำได้จาก README | ใช้คำสั่ง CLI เดิมแล้วได้ผลเดิม |
| NFR-3 | โค้ดแยกตามหน้าที่ | model/solver/CLI แยกไฟล์กัน |

## 5) Input / Output Contract

### Input

| Name | หน่วย | ชนิด | เงื่อนไข | ตัวอย่าง |
|---|---:|---|---|---|
| `IDSS` | mA | float | `> 0` | 10 |
| `VP` | V | float | `< 0` (N-channel) | -4 |
| `VGS` | V | float | ใช้ช่วง `VP..0` สำหรับ transfer | -2 |
| `VDD` | V | float | `> 0` | 16 |
| `RD` | kΩ | float | `>= 0` | 2 |
| `RS` | kΩ | float | `> 0` (self-bias ต้องมี RS) | 1 |

### Output

| Name | หน่วย | เงื่อนไข/ความหมาย |
|---|---:|---|
| `ID` | mA | กระแส drain จาก Shockley |
| `IDQ` | mA | กระแส drain ที่จุดทำงาน |
| `VGSQ` | V | แรงดัน gate-source ที่จุดทำงาน |
| `VDS` | V | `VDD - IDQ*(RD+RS)` |
| `status` | - | `saturation` / `cutoff` / `invalid` / `model-warning` |

### กรณีที่ต้องไม่ให้คำตอบมั่ว
- `VGS < VP` -> cutoff (ID = 0)
- `VP >= 0` หรือ `IDSS <= 0` -> invalid input
- `VGS > 0` -> นอก scope โมเดลนี้ (error)
- `VDS < VGS - VP` -> ไม่อยู่ใน saturation ที่โมเดล Shockley ใช้ตรง ๆ (warning)

## 6) Acceptance Criteria (>= 4)

| ID | Given | When | Then |
|---|---|---|---|
| AC-1 | IDSS=10 mA, VP=-4 V, VGS=-2 V | คำนวณ transfer | ได้ `ID = 2.5 mA` |
| AC-2 | IDSS=10 mA, VP=-4 V, VGS=0 V | คำนวณ transfer | ได้ `ID = 10 mA` |
| AC-3 | IDSS=10 mA, VP=-4 V, VGS=-4 V (หรือ <=VP) | คำนวณ transfer | ได้ `ID = 0 mA` |
| AC-4 | VDD=16 V, RD=2 kΩ, RS=1 kΩ, IDSS=10 mA, VP=-4 V | คำนวณ self-bias | ได้ `IDQ≈2.147 mA, VGSQ≈-2.147 V, VDS≈9.56 V` และสถานะ saturation |
| AC-5 | VP=+2 V (ผิดชนิด) | ตรวจ input | โปรแกรมปฏิเสธ/แจ้ง invalid โดยไม่คำนวณต่อ |

## 7) Architecture / Data flow

![JFET Analyzer data flow](architecture.png)


```text
[CLI args / Notebook inputs]
          |
          v
     [validate_input]  --invalid--> [error message + exit/warning]
          |
          +--> [transfer model] ---> [ID-VGS table] ---> [plot ID(mA) vs VGS(V)]
          |
          +--> [self-bias solver] -> [IDQ,VGSQ,VDS,status] -> [print/report]
                                         |
                                         +--> [region check / warning]
```

### Module responsibilities
- `src/jfet_model.py`: คำนวณ `ID` จาก Shockley, สร้างจุดกราฟ transfer, ตรวจช่วง VGS
- `src/self_bias.py`: แก้ self-bias (`VGS = -ID*RS`) หา Q-point และตรวจ region
- `src/main.py`: parse CLI, เรียกโมเดล, พิมพ์ผล, เซฟกราฟ

## 8) Design decision (สั้น ๆ)

- เลือก CLI + matplotlib เพราะตรง scope (ไม่ใช่เว็บ) และตรวจซ้ำได้ง่าย
- แยก `model` กับ `solver` เพื่อทดสอบสมการได้อิสระจากการพล็อต
- fix scope เป็น N-channel (`VP < 0`) เพื่อลดความกำกวมของเครื่องหมายและเงื่อนไข
- ใช้หน่วย mA/kΩ/V ใน interface เพราะตรงกับโจทย์และคำนวณตรงกัน (`mA*kΩ = V`)

## 9) Design review note

Design reviewed and approved by me: YES  
เหตุผล/สิ่งที่แก้ก่อนอนุมัติ:
- ตรวจสูตร Shockley และเงื่อนไขช่วงใช้งาน (`VP <= VGS <= 0`, saturation check) ให้ตรงกับโจทย์
- ยืนยันว่าเคสตัวอย่าง self-bias ให้ค่า `IDQ≈2.147 mA, VGSQ≈-2.147 V, VDS≈9.56 V` และโปรแกรมรันได้จริง
- ตัดฟีเจอร์นอก scope (เว็บ/SPICE/MOSFET) ออกเพื่อให้ PoC เล็กและตรวจง่าย