"""Exam-ready Markdown study notes for Digital Electronics, Graph Theory, IKS, and English Literature.

Course: MES Abasaheb Garware College — FY BCA (Science) Semester I (NEP 2024)
Subjects covered:
  - Digital Electronics (ELC-113-TH / sub-elec): Units 1, 2, 3
  - Graph Theory (MTC-111-TH / sub-math): Units 1, 2, 3, 4
  - Indian Knowledge System (GEN-100-IKS / sub-iks): Modules 1, 2, 3
  - English Prose & Poetry (AEC-101-ENG / sub-eng): Literary Gleam Master Guide
"""

NOTES_ELEC_MATH_IKS = [
    # =========================================================================
    # 1. DIGITAL ELECTRONICS — UNIT 1
    # =========================================================================
    {
        "id": "note-elec-u1",
        "subjectId": "sub-elec",
        "unitId": "sub-elec-u1",
        "title": "Digital Electronics Unit 1: Number Systems, Codes & Binary Arithmetic",
        "sourceType": "exam_cheat_sheet",
        "isPinned": False,
        "markdownBody": """# Digital Electronics — Unit 1: Number Systems, Codes & Binary Arithmetic

## 1. Positional Number Systems Comparison

Every positional number system is defined by its **base (radix `r`)** and uses digits from `0` to `r - 1`.

| Number System | Base (Radix) | Valid Digits / Symbols | Bit Group Size | Example |
| --- | --- | --- | --- | --- |
| **Decimal** | `10` | `0–9` | — | `(245.5)₁₀` |
| **Binary** | `2` | `0, 1` | `1 bit` | `(1101.101)₂` |
| **Octal** | `8` | `0–7` | `3 bits` (`2³ = 8`) | `(357.4)₈` |
| **Hexadecimal** | `16` | `0–9, A(10), B(11), C(12), D(13), E(14), F(15)` | `4 bits` (`2⁴ = 16`) | `(2F.A)₁₆` |

### Quick Binary ↔ Octal ↔ Hex Reference (0 to 15)

| Decimal | 4-Bit Binary | Octal | Hex | Decimal | 4-Bit Binary | Octal | Hex |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `0000` | 0 | 0 | 8 | `1000` | 10 | 8 |
| 1 | `0001` | 1 | 1 | 9 | `1001` | 11 | 9 |
| 2 | `0010` | 2 | 2 | 10 | `1010` | 12 | A |
| 3 | `0011` | 3 | 3 | 11 | `1011` | 13 | B |
| 4 | `0100` | 4 | 4 | 12 | `1100` | 14 | C |
| 5 | `0101` | 5 | 5 | 13 | `1101` | 15 | D |
| 6 | `0110` | 6 | 6 | 14 | `1110` | 16 | E |
| 7 | `0111` | 7 | 7 | 15 | `1111` | 17 | F |

---

## 2. Inter-Conversions Between Number Systems (Worked Examples)

### A. Decimal → Any Base `r` (Binary / Octal / Hex)
- **Integer part:** Repeatedly divide by `r`; record remainders; read **bottom-to-top (MSB → LSB)**.
- **Fractional part:** Repeatedly multiply by `r`; record integer carries; read **top-to-bottom**.

#### Worked Example 1: Convert `(45.625)₁₀` to Binary
1. **Integer part (`45`):**
   - `45 ÷ 2 = 22`, Remainder = `1` (LSB)
   - `22 ÷ 2 = 11`, Remainder = `0`
   - `11 ÷ 2 = 5`, Remainder = `1`
   - `5 ÷ 2 = 2`, Remainder = `1`
   - `2 ÷ 2 = 1`, Remainder = `0`
   - `1 ÷ 2 = 0`, Remainder = `1` (MSB)
   - Read bottom-up: `(45)₁₀ = (101101)₂`
2. **Fractional part (`0.625`):**
   - `0.625 × 2 = 1.25` → Carry = `1`
   - `0.25 × 2 = 0.50` → Carry = `0`
   - `0.50 × 2 = 1.00` → Carry = `1` (stops at `.00`)
   - Read top-down: `(0.625)₁₀ = (0.101)₂`
3. **Final Answer:** `(45.625)₁₀ = (101101.101)₂`

#### Worked Example 2: Convert `(347)₁₀` to Octal and Hexadecimal
- **To Octal (÷ 8):** `347 ÷ 8 = 43 R 3`, `43 ÷ 8 = 5 R 3`, `5 ÷ 8 = 0 R 5` → **`(533)₈`**
- **To Hex (÷ 16):** `347 ÷ 16 = 21 R 11 (B)`, `21 ÷ 16 = 1 R 5`, `1 ÷ 16 = 0 R 1` → **`(15B)₁₆`**

### B. Any Base `r` → Decimal (Weighted Positional Sum)
Multiply each digit by `r^position` (positive powers left of point, negative powers right of point).

#### Worked Example 3: Convert `(2A.8)₁₆` to Decimal
- `2 × 16¹ + 10 × 16⁰ + 8 × 16⁻¹ = 32 + 10 + 0.5 = (42.5)₁₀`

### C. Direct Shortcuts: Binary ↔ Octal (3-bit groups) & Binary ↔ Hex (4-bit groups)
- Group bits starting from the **binary point outward** (pad with leading `0`s on the left, trailing `0`s on the right).

#### Worked Example 4: Convert `(11011010.11)₂` to Hex & Octal
- **To Hex (4-bit nibbles):** `1101` `1010` `.` `1100` → `D` `A` `.` `C` = **`(DA.C)₁₆`**
- **To Octal (3-bit groups):** `011` `011` `010` `.` `110` → `3` `3` `2` `.` `6` = **`(332.6)₈`**

---

## 3. Digital Codes: BCD, Gray Code, ASCII & Parity

### A. BCD (8421 Binary Coded Decimal) vs Pure Binary
- In **8421 BCD**, **each decimal digit (0–9)** is independently encoded as its 4-bit binary equivalent.
- **Invalid BCD codes:** `1010 (10)` through `1111 (15)` never occur in valid BCD.
- **BCD Addition Rule:** Add two 4-bit BCD digits normally. If the sum is `> 9` (i.e., `1010–1111`) OR generates a carry out of the 4-bit group, **add `6 (0110)`** to correct it and propagate the carry to the next BCD digit.

| Feature | Pure Binary | 8421 BCD |
| --- | --- | --- |
| Encoding unit | Whole number converted at once | Each decimal digit encoded as 4 bits |
| Example: `(29)₁₀` | `(11101)₂` (5 bits) | `0010 1001` (8 bits) |
| Bit efficiency | Compact (fewer bits) | Requires more bits (wastes 6 states/nibble) |
| Primary use | CPU ALU arithmetic | 7-segment displays, calculators, digital clocks |

### B. Gray Code (Unit-Distance / Reflected Binary Code)
- **Key Property:** Adjacent numbers differ in **only ONE bit position** — eliminates glitches/ambiguous transitions in mechanical rotary encoders and K-Map labeling.
- Gray code is **unweighted** (cannot be directly used for arithmetic).

#### Binary-to-Gray Conversion Rule (`B₃B₂B₁B₀ → G₃G₂G₁G₀`)
1. Copy MSB directly: `G₃ = B₃`
2. XOR each adjacent binary pair: `G₂ = B₃ ⊕ B₂`, `G₁ = B₂ ⊕ B₁`, `G₀ = B₁ ⊕ B₀`

#### Worked Example 5: Binary `(1011)₂` → Gray Code
- `G₃ = 1`
- `G₂ = 1 ⊕ 0 = 1`
- `G₁ = 0 ⊕ 1 = 1`
- `G₀ = 1 ⊕ 1 = 0`
- **Result:** `(1011)₂ = (1110)_Gray`

#### Gray-to-Binary Conversion Rule (`G₃G₂G₁G₀ → B₃B₂B₁B₀`)
1. Copy MSB directly: `B₃ = G₃`
2. XOR previous binary bit with current Gray bit: `B₂ = B₃ ⊕ G₂`, `B₁ = B₂ ⊕ G₁`, `B₀ = B₁ ⊕ G₀`

#### Worked Example 6: Gray `(1110)_Gray` → Binary
- `B₃ = 1`
- `B₂ = 1 ⊕ 1 = 0`
- `B₁ = 0 ⊕ 1 = 1`
- `B₀ = 1 ⊕ 0 = 1`
- **Result:** `(1110)_Gray = (1011)₂`

### C. ASCII (American Standard Code for Information Interchange)
- Standard **7-bit alphanumeric code** representing `2⁷ = 128` characters (`0` to `127`); stored in 1 byte (8th bit used for parity or Extended ASCII `128–255`).
- **Must-Know ASCII Anchors:**
  - Control characters: `0–31` (e.g., `LF = 10`, `CR = 13`, `ESC = 27`)
  - Space (`' '`): `32` (`0x20`)
  - Digits `'0'–'9'`: `48–57` (`0x30–0x39`)
  - Uppercase `'A'–'Z'`: `65–90` (`0x41–0x5A`)
  - Lowercase `'a'–'z'`: `97–122` (`0x61–0x7A`) — note: `'a' - 'A' = 32` (only bit 5 differs!)

### D. Parity Bit (Error Detection Code)
An extra bit appended to a data word to detect **any single-bit (or odd number of) transmission errors**:
- **Even Parity:** Parity bit `P` is chosen so total number of `1`s (data + `P`) is **even** (`P = D₃ ⊕ D₂ ⊕ D₁ ⊕ D₀`).
- **Odd Parity:** Parity bit `P` is chosen so total number of `1`s (data + `P`) is **odd** (`P = (D₃ ⊕ D₂ ⊕ D₁ ⊕ D₀)'`).
- *Example:* For 4-bit data `1011` (three `1`s): Even parity bit = `1` (`10111`, four `1`s); Odd parity bit = `0` (`10110`, three `1`s).
- *Limitation:* Cannot detect an even number of bit flips (e.g., 2 errors) and cannot correct errors on its own.

---

## 4. Signed Number Representations & Complements

For an `n`-bit binary word, the **MSB is the sign bit** (`0` = positive `+`, `1` = negative `-`).

| Representation | Positive `+5` (4-bit) | Negative `-5` (4-bit) | Zero Representation | `n`-Bit Range |
| --- | --- | --- | --- | --- |
| **Unsigned** | `0101` | Not possible | `0000` | `0` to `2ⁿ − 1` |
| **Signed Magnitude** | `0101` | `1101` | Dual: `+0 (0000)`, `-0 (1000)` | `−(2ⁿ⁻¹ − 1)` to `+(2ⁿ⁻¹ − 1)` |
| **1's Complement** | `0101` | `1010` (flip all bits) | Dual: `+0 (0000)`, `-0 (1111)` | `−(2ⁿ⁻¹ − 1)` to `+(2ⁿ⁻¹ − 1)` |
| **2's Complement** | `0101` | `1011` (1's comp + 1) | **Unique:** `0000` | **`−2ⁿ⁻¹` to `+(2ⁿ⁻¹ − 1)`** |

- **Shortcut for 2's Complement:** Scan from right (LSB) to left; copy all bits up to and including the **first `1`**, then **invert all remaining bits** to the left.
  - *Example:* `0101` → keep rightmost `1`, flip `010` → `1011`.

---

## 5. Binary Arithmetic & Complement Subtraction Rules

### Basic Binary Rules
- **Addition:** `0+0=0`, `0+1=1`, `1+0=1`, `1+1 = 0` (Carry `1`), `1+1+1 = 1` (Carry `1`)
- **Subtraction:** `0-0=0`, `1-0=1`, `1-1=0`, `0-1 = 1` (Borrow `1`)

### Subtraction Using 1's Complement (`A − B`)
1. Pad `A` and `B` to equal bit width. Take **1's complement of subtrahend `B`**.
2. Add `A + (1's comp of B)`.
3. **Check End-Around Carry (EAC):**
   - **Carry = `1`:** Result is **positive**. **Add the carry (`+1`) to the LSB** (End-Around Carry).
   - **Carry = `0`:** Result is **negative** in 1's complement form. Take the **1's complement** of the sum and attach a **`−` sign**.

#### Worked Example 7 (1's Complement): Compute `1101 − 1001` (`13 − 9`) and `1001 − 1101` (`9 − 13`)
- **Case 1 (`13 − 9`):**
  - 1's comp of `1001` = `0110`
  - `1101 + 0110 = (1) 0011` → Carry = `1`
  - Add EAC: `0011 + 1 = +0100` (`+4`)
- **Case 2 (`9 − 13`):**
  - 1's comp of `1101` = `0010`
  - `1001 + 0010 = (0) 1011` → Carry = `0` (negative!)
  - Take 1's comp of `1011` = `0100` → **`−0100` (`−4`)**

### Subtraction Using 2's Complement (`A − B`) — Preferred in Modern CPUs
1. Pad `A` and `B` to equal bit width. Take **2's complement of subtrahend `B`**.
2. Add `A + (2's comp of B)`.
3. **Check Final Carry Out:**
   - **Carry = `1`:** Result is **positive**. **DISCARD the carry**; remaining bits are the exact answer.
   - **Carry = `0`:** Result is **negative** in 2's complement form. Take the **2's complement** of the sum and attach a **`−` sign**.

#### Worked Example 8 (2's Complement): Compute `1101 − 1001` (`13 − 9`) and `1001 − 1101` (`9 − 13`)
- **Case 1 (`13 − 9`):**
  - 2's comp of `1001` = `0110 + 1 = 0111`
  - `1101 + 0111 = (1) 0100` → Carry = `1` → Discard carry → **`+0100` (`+4`)**
- **Case 2 (`9 − 13`):**
  - 2's comp of `1101` = `0010 + 1 = 0011`
  - `1001 + 0011 = (0) 1100` → Carry = `0` (negative!)
  - Take 2's comp of `1100` = `0011 + 1 = 0100` → **`−0100` (`−4`)**

### Exam Comparison: 1's Complement vs 2's Complement Subtraction

| Condition | 1's Complement Rule | 2's Complement Rule |
| --- | --- | --- |
| **Final Carry = 1** | Positive: **Add End-Around Carry (`+1`)** to LSB | Positive: **Discard the carry** |
| **Final Carry = 0** | Negative: Take **1's complement** & add `−` | Negative: Take **2's complement** & add `−` |
| **Hardware speed** | Slower (requires extra carry-add cycle) | Faster (single addition step) |
""",
    },

    # =========================================================================
    # 2. DIGITAL ELECTRONICS — UNIT 2
    # =========================================================================
    {
        "id": "note-elec-u2",
        "subjectId": "sub-elec",
        "unitId": "sub-elec-u2",
        "title": "Digital Electronics Unit 2: Logic Gates, Boolean Algebra, Universal Gates & K-Maps",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": """# Digital Electronics — Unit 2: Logic Gates, Boolean Algebra, Universal Gates & K-Maps

## 1. Logic Gates, Truth Tables & 74xx TTL IC Numbers

| Gate | Category | Boolean Equation | 74xx IC No. | IC Description (14-Pin DIP) | Output = 1 When... |
| --- | --- | --- | --- | --- | --- |
| **NOT** | Basic | `Y = A'` | **IC 7404** | Hex Inverter (6 gates) | Input is `0` |
| **AND** | Basic | `Y = A · B` | **IC 7408** | Quad 2-input AND (4 gates) | ALL inputs are `1` |
| **OR** | Basic | `Y = A + B` | **IC 7432** | Quad 2-input OR (4 gates) | AT LEAST ONE input is `1` |
| **NAND** | **Universal** | `Y = (A · B)'` | **IC 7400** | Quad 2-input NAND (4 gates) | AT LEAST ONE input is `0` |
| **NOR** | **Universal** | `Y = (A + B)'` | **IC 7402** | Quad 2-input NOR (4 gates) | ALL inputs are `0` |
| **XOR** | Derived | `Y = A ⊕ B = A'B + AB'` | **IC 7486** | Quad 2-input XOR (4 gates) | Inputs are **DIFFERENT** (odd `1`s) |
| **XNOR** | Derived | `Y = A ⊙ B = AB + A'B'` | **IC 74266** | Quad 2-input XNOR (4 gates) | Inputs are **EQUAL** (even `1`s) |

> **Lab Pinout Tip:** On standard 14-pin TTL ICs (`7400, 7404, 7408, 7432, 7486`), **Pin 14 = `Vcc (+5V)`** and **Pin 7 = `GND`**. Watch out: **IC 7402 (NOR)** has its output on Pin 1 and inputs on Pins 2 & 3 (reversed compared to 7400/7408/7432!).

### Master 2-Input Truth Table

| `A` | `B` | `AND (A·B)` | `OR (A+B)` | `NAND (A·B)'` | `NOR (A+B)'` | `XOR (A⊕B)` | `XNOR (A⊙B)` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 1 | 1 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 |

---

## 2. Boolean Algebra Laws & De Morgan's Theorems

| Law / Theorem | OR Form (Sum) | AND Form (Product) |
| --- | --- | --- |
| **Identity Law** | `A + 0 = A` | `A · 1 = A` |
| **Null / Annulment Law** | `A + 1 = 1` | `A · 0 = 0` |
| **Idempotent Law** | `A + A = A` | `A · A = A` |
| **Inverse / Complement** | `A + A' = 1` | `A · A' = 0` |
| **Involution (Double Negation)** | `(A')' = A` | — |
| **Commutative Law** | `A + B = B + A` | `A · B = B · A` |
| **Associative Law** | `(A + B) + C = A + (B + C)` | `(A · B) · C = A · (B · C)` |
| **Distributive Law** | `A · (B + C) = AB + AC` | **`A + BC = (A + B)(A + C)`** |
| **Absorption Law** | `A + AB = A` | `A(A + B) = A` |
| **Redundancy Law** | **`A + A'B = A + B`** | `A(A' + B) = AB` |
| **Consensus Theorem** | `AB + A'C + BC = AB + A'C` | `(A+B)(A'+C)(B+C) = (A+B)(A'+C)` |

### De Morgan's Theorems ("Break the Bar, Change the Sign")
1. **First Theorem:** `(A + B)' = A' · B'` (NOR gate = Bubbled-input AND gate)
2. **Second Theorem:** `(A · B)' = A' + B'` (NAND gate = Bubbled-input OR gate)

#### Worked Example 1: Simplify `Y = (A + B)(A + C) + A'B`
1. Apply Distributive Law `(A + B)(A + C) = A + BC`:
   `Y = A + BC + A'B`
2. Apply Redundancy Law `A + A'B = A + B`:
   `Y = A + B + BC`
3. Apply Absorption Law `B + BC = B`:
   **`Y = A + B`**

---

## 3. Universal Gates: Implementing Any Gate Using Only NAND or Only NOR

Because **NAND** and **NOR** can each synthesize `NOT`, `AND`, and `OR`, either gate alone can build **any** digital circuit.

### Gate Realization Summary Table

| Target Gate | NAND-Only Expression | # NANDs | NOR-Only Expression | # NORs |
| --- | --- | --- | --- | --- |
| **NOT (`A'`)** | `(A · A)'` (tie inputs together) | **1** | `(A + A)'` (tie inputs together) | **1** |
| **AND (`A·B`)** | `((A · B)')'` (NAND → NOT) | **2** | `(A' + B')'` (invert inputs → NOR) | **3** |
| **OR (`A+B`)** | `(A' · B')'` (invert inputs → NAND) | **3** | `((A + B)')'` (NOR → NOT) | **2** |
| **XOR (`A⊕B`)** | Let `T = (AB)'`; `Y = ((A·T)' · (B·T)')'` | **4** | `((A+B)' + ((A+A')...))` → XNOR + NOT | **5** |
| **XNOR (`A⊙B`)** | XOR output → NAND inverter | **5** | Let `T = (A+B)'`; `Y = ((A+T)' + (B+T)')'` | **4** |

> **Exam Proof of 4-NAND XOR:**
> Let `T = (A·B)' = A' + B'`.
> Gate 2: `(A · T)' = (A(A' + B'))' = (AB')'`.
> Gate 3: `(B · T)' = (B(A' + B'))' = (A'B)'`.
> Gate 4: `((AB')' · (A'B)')' = AB' + A'B = A ⊕ B` (by De Morgan's Law).

---

## 4. Standard Forms: SOP vs POS

| Feature | SOP (Sum of Products) | POS (Product of Sums) |
| --- | --- | --- |
| **Structure** | OR of AND terms: `AB' + A'C` | AND of OR terms: `(A + B')(A' + C)` |
| **Canonical Term** | **Minterm (`mᵢ`)** — product containing all variables | **Maxterm (`Mᵢ`)** — sum containing all variables |
| **Variable Rule** | `1` → Uncomplemented (`A`), `0` → Complemented (`A'`) | `0` → Uncomplemented (`A`), `1` → Complemented (`A'`) |
| **Notation** | `F(A,B,C) = Σm(1, 3, 5, 7)` (lists rows where `F = 1`) | `F(A,B,C) = ΠM(0, 2, 4, 6)` (lists rows where `F = 0`) |
| **2-Level Gate Form** | AND-OR (equivalently **NAND-NAND**) | OR-AND (equivalently **NOR-NOR**) |
| **Conversion Rule** | Complement the index set: `Σm(1,3,5,7) = ΠM(0,2,4,6)` | Complement the index set: `ΠM(0,2,4,6) = Σm(1,3,5,7)` |

---

## 5. Karnaugh Maps (K-Maps): 2-, 3-, and 4-Variable Minimization

An `n`-variable K-Map has `2ⁿ` cells arranged in **Gray-code sequence (`00, 01, 11, 10`)** so adjacent cells differ by **exactly 1 variable** (including wrap-around edges and all four corners).

### 3-Variable K-Map Cell Indices `F(A, B, C)`

| `A / BC` | `00` (`B'C'`) | `01` (`B'C`) | `11` (`BC`) | `10` (`BC'`) |
| --- | --- | --- | --- | --- |
| `0` (`A'`) | `m₀` | `m₁` | `m₃` | `m₂` |
| `1` (`A`) | `m₄` | `m₅` | `m₇` | `m₆` |

### 4-Variable K-Map Cell Indices `F(A, B, C, D)`

| `AB / CD` | `00` (`C'D'`) | `01` (`C'D`) | `11` (`CD`) | `10` (`CD'`) |
| --- | --- | --- | --- | --- |
| `00` (`A'B'`) | `m₀` | `m₁` | `m₃` | `m₂` |
| `01` (`A'B`) | `m₄` | `m₅` | `m₇` | `m₆` |
| `11` (`AB`) | `m₁₂` | `m₁₃` | `m₁₅` | `m₁₄` |
| `10` (`AB'`) | `m₈` | `m₉` | `m₁₁` | `m₁₀` |

### Golden Rules of K-Map Grouping
1. **Group sizes must be powers of 2:** `1, 2 (Pair), 4 (Quad), 8 (Octet), 16`.
   - **Pair (`2`)** eliminates **1 variable**.
   - **Quad (`4`)** eliminates **2 variables**.
   - **Octet (`8`)** eliminates **3 variables**.
2. **Make groups as LARGE as possible** and use the **FEWEST groups** needed to cover every required cell.
3. **Wrap-around is valid:** Top row touches bottom row; left column touches right column; the 4 corners (`m₀, m₂, m₈, m₁₀`) form a valid Quad (`B'D'`).
4. **Overlapping is allowed** if it creates a larger group, but never add a **redundant group** whose cells are already completely covered by other groups.
5. **Essential Prime Implicants (EPIs):** Always select groups containing a cell that can be covered in only ONE way first.
6. **Don't-Care Conditions (`d` or `X`):** Inputs that never occur (e.g., BCD `10–15`). Include an `X` in a group **ONLY if it makes the group larger**; never create a group of only `X`s.

### Worked Example 2 (4-Variable SOP with Don't-Cares)
Minimize `F(A,B,C,D) = Σm(0, 1, 2, 5, 8, 9, 10) + d(7, 15)`.

| `AB / CD` | `00` | `01` | `11` | `10` |
| --- | --- | --- | --- | --- |
| `00` | **1** (`m₀`) | **1** (`m₁`) | 0 | **1** (`m₂`) |
| `01` | 0 | **1** (`m₅`) | `X` (`m₇`) | 0 |
| `11` | 0 | 0 | `X` (`m₁₅`) | 0 |
| `10` | **1** (`m₈`) | **1** (`m₉`) | 0 | **1** (`m₁₀`) |

- **Group 1 (Quad — 4 corners `m₀, m₂, m₈, m₁₀`):** `A` changes, `C` changes; `B=0, D=0` stay fixed → **`B'D'`**
- **Group 2 (Quad — wrap-around top & bottom left `m₀, m₁, m₈, m₉`):** `A` changes, `D` changes; `B=0, C=0` stay fixed → **`B'C'`**
- **Group 3 (Pair — `m₁, m₅`):** `A=0, C=0, D=1` stay fixed → **`A'C'D`** (Note: `m₅` + `X(m₇)` gives `A'BD`, same size; `X(m₁₅)` isn't needed.)
- **Minimized SOP:** **`F = B'D' + B'C' + A'C'D`**

### Worked Example 3 (3-Variable POS Minimization — Grouping `0`s)
Minimize `F(A,B,C) = ΠM(0, 2, 4, 5, 6)`.
- Plot **`0`** at cells `0, 2, 4, 5, 6` (and `1` at `1, 3, 7`):
  - **Quad of `0`s (`0, 2, 4, 6` — left & right columns wrap-around):** `C = 0` is constant → Maxterm sum = **`(C)`**
  - **Pair of `0`s (`4, 5`):** `A = 1, B = 0` are constant → Remember POS rule (`1` → complemented, `0` → uncomplemented!) → **`(A' + B)`**
- **Minimized POS:** **`F = C · (A' + B)`**
""",
    },

    # =========================================================================
    # 3. DIGITAL ELECTRONICS — UNIT 3
    # =========================================================================
    {
        "id": "note-elec-u3",
        "subjectId": "sub-elec",
        "unitId": "sub-elec-u3",
        "title": "Digital Electronics Unit 3: Combinational Circuits & MSI ICs",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": """# Digital Electronics — Unit 3: Combinational Circuits & MSI ICs

A **combinational circuit** has outputs that depend **solely on the present inputs** (no memory/feedback).

---

## 1. Binary Adders & Subtractors

### A. Half Adder (HA) vs Full Adder (FA)

| Circuit | Inputs | Outputs | Boolean Equations | Gate Implementation |
| --- | --- | --- | --- | --- |
| **Half Adder** | `A, B` | `S` (Sum), `C` (Carry) | `S = A ⊕ B` ; `C = A · B` | 1 XOR + 1 AND |
| **Full Adder** | `A, B, Cᵢₙ` | `S` (Sum), `Cₒᵤₜ` (Carry) | `S = A ⊕ B ⊕ Cᵢₙ` ; `Cₒᵤₜ = AB + Cᵢₙ(A ⊕ B)` (or `AB + BCᵢₙ + ACᵢₙ`) | **2 Half Adders + 1 OR gate** |

#### Full Adder Truth Table

| `A` | `B` | `Cᵢₙ` | Sum (`S`) | Carry (`Cₒᵤₜ`) |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

### B. Half Subtractor (HS) vs Full Subtractor (FS)

| Circuit | Inputs | Outputs | Boolean Equations |
| --- | --- | --- | --- |
| **Half Subtractor** | `A, B` | `D` (Diff), `Bₒᵤₜ` (Borrow) | `D = A ⊕ B` ; `Bₒᵤₜ = A' · B` |
| **Full Subtractor** | `A, B, Bᵢₙ` | `D` (Diff), `Bₒᵤₜ` (Borrow) | `D = A ⊕ B ⊕ Bᵢₙ` ; `Bₒᵤₜ = A'B + Bᵢₙ(A ⊕ B)'` |

---

## 2. 4-Bit Parallel Adder & Universal Nibble Adder-Subtractor (IC 7483 + IC 7486)

- **IC 7483** is a **4-bit Binary Parallel Full Adder** (16-pin DIP) that adds two 4-bit nibbles `A₃A₂A₁A₀` and `B₃B₂B₁B₀` plus carry-in `C₀`, producing `S₃S₂S₁S₀` and carry-out `C₄`.
- By feeding `B₃–B₀` through four **XOR gates (IC 7486)** controlled by a single **Mode Control line `M`** (also tied to `C₀`), the same hardware performs both **Addition** and **2's Complement Subtraction**:

| Mode (`M = C₀`) | XOR Gate Output (`Bᵢ ⊕ M`) | Effective Operation by IC 7483 |
| --- | --- | --- |
| **`M = 0` (ADD)** | `Bᵢ ⊕ 0 = Bᵢ` (passes unchanged) | `S = A + B + 0 = A + B` |
| **`M = 1` (SUB)** | `Bᵢ ⊕ 1 = Bᵢ'` (1's complement of `B`) | `S = A + B' + 1 = A − B` (2's complement!) |

#### Worked Example: `A = 1011 (11)`, `B = 0101 (5)` with `M = 1` (Subtract)
1. XOR gates invert `B`: `B' = 1010`.
2. `C₀ = M = 1`.
3. IC 7483 computes `1011 + 1010 + 1 = (1) 0110`.
4. Since `C₄ = 1`, discard carry → Answer = **`+0110 (+6)`**.

---

## 3. Ex-OR as 4-Bit Parity Generator & Parity Checker

- **Parity Generator (Transmitter):** Uses a tree of 3 XOR gates (IC 7486) on 4-bit data `D₃D₂D₁D₀`:
  - **Even Parity Bit:** `Pₑ = D₃ ⊕ D₂ ⊕ D₁ ⊕ D₀` (outputs `1` when data has an odd number of `1`s, making the 5-bit frame even).
  - **Odd Parity Bit:** `Pₒ = Pₑ'` (add one inverter/XOR with `1`).
- **Parity Checker (Receiver):** XORs all 5 received bits `(D₃ ⊕ D₂ ⊕ D₁ ⊕ D₀ ⊕ P)`:
  - For **Even Parity system:** Output `E = 0` → **No error**; Output `E = 1` → **Single-bit error detected**.

---

## 4. Multiplexers (MUX) & Demultiplexers (DEMUX)

### A. Multiplexer (Data Selector: `2ⁿ : 1`)
Routes **one of `2ⁿ` data inputs** to a **single output `Y`**, controlled by `n` **select lines**.

- **4:1 MUX (`n = 2` select lines `S₁, S₀`; inputs `I₀–I₃`):**
  `Y = S₁'S₀'·I₀ + S₁'S₀·I₁ + S₁S₀'·I₂ + S₁S₀·I₃`
- **8:1 MUX (`n = 3` select lines `S₂, S₁, S₀`; inputs `I₀–I₇`, e.g., IC 74151):**
  `Y = S₂'S₁'S₀'I₀ + S₂'S₁'S₀I₁ + ... + S₂S₁S₀I₇`

| `S₁` | `S₀` | 4:1 MUX Output (`Y`) |
| --- | --- | --- |
| 0 | 0 | `I₀` |
| 0 | 1 | `I₁` |
| 1 | 0 | `I₂` |
| 1 | 1 | `I₃` |

> **Universal Logic Trick:** Any `n`-variable Boolean function can be implemented directly using a `2ⁿ⁻¹ : 1` MUX by connecting `n − 1` variables to select lines and feeding `0`, `1`, `D`, or `D'` to the data inputs!

### B. Demultiplexer (Data Distributor: `1 : 2ⁿ`)
Routes a **single data input `D`** to **one of `2ⁿ` outputs**, chosen by `n` select lines.

- **1:4 DEMUX (`S₁, S₀`):**
  - `Y₀ = S₁'S₀'·D`, `Y₁ = S₁'S₀·D`, `Y₂ = S₁S₀'·D`, `Y₃ = S₁S₀·D`
- **1:8 DEMUX:** 3 select lines (`S₂, S₁, S₀`), 8 outputs (`Y₀–Y₇`). (A Decoder with an Enable pin doubles as a DEMUX by feeding data `D` into the Enable pin!)

| Parameter | Multiplexer (MUX) | Demultiplexer (DEMUX) |
| --- | --- | --- |
| Alias | Data Selector (Many-to-One) | Data Distributor (One-to-Many) |
| Inputs / Outputs | `2ⁿ` inputs, `1` output | `1` input, `2ⁿ` outputs |
| Select Lines | `n` | `n` |
| Common Role | Parallel-to-serial, function generator | Serial-to-parallel, address decoding |

---

## 5. Encoders & Priority Encoders

An **Encoder** converts `2ⁿ` active input lines into an `n`-bit binary code (reverse of decoder).

### A. Decimal-to-BCD (10:4) & Octal-to-Binary (8:3) Encoders
For an **8:3 Octal-to-Binary Encoder** (inputs `D₀–D₇`, outputs `A₂A₁A₀`):
- `A₂ = D₄ + D₅ + D₆ + D₇`
- `A₁ = D₂ + D₃ + D₆ + D₇`
- `A₀ = D₁ + D₃ + D₅ + D₇`
- *Decimal-to-BCD (10:4) adds `A₃ = D₈ + D₉`.*

### B. Priority Encoder (e.g., IC 74147 / IC 74148)
- **Flaw of ordinary encoders:** If two inputs are HIGH simultaneously (e.g., `D₃ = 1` and `D₆ = 1`), the OR gates produce garbage (`3 | 6 = 7`); also `D₀ = 1` is indistinguishable from "no input active".
- **Solution:** A **Priority Encoder** assigns priority (highest index wins: `D₇ > D₆ > ... > D₀`) and adds a **Valid output bit (`V`)** (`V = 1` when any input is active; `V = 0` when all inputs are `0`).

---

## 6. Decoders: IC 74138 & BCD-to-7-Segment IC 7447

A **Decoder** takes an `n`-bit binary code and activates **exactly one** of up to `2ⁿ` output lines.

### A. IC 74138 (3-to-8 Line Decoder / Demultiplexer)
- **Inputs:** 3 select/address inputs `A, B, C` (`C` = MSB, `A` = LSB).
- **Outputs:** 8 **active-LOW** outputs `Y₀'` to `Y₇'` (the selected output goes `0`; all others stay `1`).
- **3 Enable Pins (ALL must be satisfied to enable the chip):**
  - `G₁ = 1` (active-HIGH) **AND** `G₂A' = 0` (active-LOW) **AND** `G₂B' = 0` (active-LOW).
  - If any enable pin is inactive, **all 8 outputs stay HIGH (`1`)**.
- **Uses:** Memory chip selection, 1:8 DEMUX (feed data to `G₂A'`), cascading two 74138s into a 4-to-16 decoder.

### B. IC 7447 (BCD-to-7-Segment Decoder / Driver)
- Converts 4-bit BCD (`D C B A`, digits `0–9`) into 7 active-LOW segment drive signals (`a, b, c, d, e, f, g`) for a **Common-Anode (CA)** 7-segment LED display (anode connected to `+5V`; a segment lights up when its IC 7447 output is **`0` / LOW**).
  *(Note: IC 7448 is the active-HIGH sibling for Common-Cathode displays.)*
- **Special Control Pins on IC 7447:**
  - `LT'` (Lamp Test, active-LOW): Forces all 7 segments ON (`8`) to check faulty LEDs.
  - `RBI'` (Ripple Blanking Input) & `BI'/RBO'` (Blanking Input/Output): Suppresses leading zeros in multi-digit displays.

#### 7-Segment Active Segments (`0` = ON for IC 7447 Common-Anode)

| BCD (`DCBA`) | Digit | Lit Segments | `a` | `b` | `c` | `d` | `e` | `f` | `g` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `0000` | **0** | a,b,c,d,e,f | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `0001` | **1** | b,c | 1 | 0 | 0 | 1 | 1 | 1 | 1 |
| `0010` | **2** | a,b,d,e,g | 0 | 0 | 1 | 0 | 0 | 1 | 0 |
| `0011` | **3** | a,b,c,d,g | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| `0100` | **4** | b,c,f,g | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| `0101` | **5** | a,c,d,f,g | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| `0110` | **6** | a,c,d,e,f,g | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| `0111` | **7** | a,b,c | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| `1000` | **8** | a,b,c,d,e,f,g | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `1001` | **9** | a,b,c,d,f,g | 0 | 0 | 0 | 0 | 1 | 0 | 0 |

---

## 7. Digital Magnitude Comparators (1-Bit, 2-Bit & 4-Bit IC 7485)

Compares two binary numbers `A` and `B`, producing 3 mutually exclusive outputs: `A > B`, `A = B`, and `A < B`.

### 1-Bit Magnitude Comparator
- **`A > B`:** `G = A · B'`
- **`A = B`:** `E = A ⊙ B = A'B' + AB` (XNOR gate)
- **`A < B`:** `L = A' · B`

### 2-Bit Magnitude Comparator (`A = A₁A₀`, `B = B₁B₀`)
Define bit-equality flags: `x₁ = (A₁ ⊙ B₁)` and `x₀ = (A₀ ⊙ B₀)`.
- **`A = B`:** `x₁ · x₀` (both MSBs and LSBs match)
- **`A > B`:** `A₁B₁' + x₁ · A₀B₀'` (MSB of `A > B`, OR MSBs tie and LSB of `A > B`)
- **`A < B`:** `A₁'B₁ + x₁ · A₀'B₀` (MSB of `A < B`, OR MSBs tie and LSB of `A < B`)

### 4-Bit Magnitude Comparator (**IC 7485**)
- Compares 4-bit words `A₃A₂A₁A₀` vs `B₃B₂B₁B₀` from MSB down to LSB.
- Includes **3 Cascading Inputs** (`I_{A>B}, I_{A=B}, I_{A<B}`) so multiple IC 7485 chips can be chained together to compare 8-bit, 12-bit, or 16-bit numbers! (For a standalone 4-bit comparison, tie `I_{A=B} = 1`, `I_{A>B} = 0`, `I_{A<B} = 0`.)
""",
    },

    # =========================================================================
    # 4. GRAPH THEORY — UNIT 1
    # =========================================================================
    {
        "id": "note-math-u1",
        "subjectId": "sub-math",
        "unitId": "sub-math-u1",
        "title": "Graph Theory Unit 1: Graph Terminology, Special Graphs & Matrix Representations",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": """# Graph Theory — Unit 1: Graph Terminology, Special Graphs & Matrix Representations

## 1. Fundamental Definitions & Types of Graphs

A **graph `G = (V, E)`** consists of a non-empty finite set of **vertices (nodes) `V`** and a set of **edges `E`** connecting pairs of vertices.
- **Order of `G`:** `n = |V|` (number of vertices).
- **Size of `G`:** `m = |E|` (number of edges).
- **Adjacent vertices:** `u` and `v` are adjacent (neighbors) if edge `e = {u, v} ∈ E`.
- **Incident:** Edge `e = {u, v}` is incident with vertices `u` and `v`.
- **Self-loop:** An edge connecting a vertex to itself (`{v, v}`).
- **Parallel (multiple) edges:** Two or more edges connecting the exact same pair of endpoints.

### Graph Classification Table

| Graph Type | Edge Type | Parallel Edges? | Self-Loops? | Real-World Graph Model |
| --- | --- | --- | --- | --- |
| **Simple Graph** | Undirected | No | No | Friendship network, LAN topology |
| **Multigraph** | Undirected | **Yes** | No | Multiple flights/cables between cities |
| **Pseudograph** | Undirected | **Yes** | **Yes** | Diagnostic network with loopback links |
| **Simple Digraph** | Directed | No | No | Task precedence, web hyperlinks |
| **Directed Multigraph** | Directed | **Yes** | **Yes** | Telephone call logs, financial transfers |

---

## 2. Vertex Degree & The Handshaking Lemma

- **Degree `deg(v)`:** Number of edges incident with `v` (**each self-loop contributes `2`** to `deg(v)`).
- **Isolated vertex:** `deg(v) = 0` (no incident edges).
- **Pendant (leaf) vertex:** `deg(v) = 1`.
- **Minimum & Maximum degree:** `δ(G) = min deg(v)`, `Δ(G) = max deg(v)`.
- **For Directed Graphs:**
  - **In-degree `deg⁻(v)`:** Number of edges entering `v`.
  - **Out-degree `deg⁺(v)`:** Number of edges leaving `v`.
  - **Digraph Sum Identity:** `∑ deg⁻(v) = ∑ deg⁺(v) = |E|`.

### Handshaking Lemma (First Theorem of Graph Theory)
> In any undirected graph `G = (V, E)`:
> **`∑_{v ∈ V} deg(v) = 2|E|`**
>
> *Proof:* Every edge `{u, v}` has two endpoints, so it adds `+1` to `deg(u)` and `+1` to `deg(v)` (or `+2` to `deg(v)` if it is a self-loop). Summing across all vertices counts every edge exactly twice.

### Odd-Degree Corollary (High-Yield Exam Proof!)
> **Every undirected graph has an EVEN number of vertices of odd degree.**
>
> *Proof:* Partition `V` into even-degree vertices `V_even` and odd-degree vertices `V_odd`.
> `∑_{v ∈ V_even} deg(v) + ∑_{v ∈ V_odd} deg(v) = 2|E|`.
> Since `2|E|` is even and `∑_{v ∈ V_even} deg(v)` is even, `∑_{v ∈ V_odd} deg(v)` must also be even. A sum of odd integers is even **only if there are an even number of terms**. Hence `|V_odd|` is even.

#### Worked Examples (Exam Numericals)
1. **Q:** *How many edges does a graph with 10 vertices have if every vertex has degree 6?*
   - **Sol:** `2|E| = 10 × 6 = 60` → **`|E| = 30`**.
2. **Q:** *Can a simple graph have degree sequence `(4, 3, 3, 2, 1)`?*
   - **Sol:** **No.** Sum of degrees = `4+3+3+2+1 = 13` (odd! There are 3 odd-degree vertices, violating the Handshaking Corollary).
3. **Q:** *A graph has 21 edges, 3 vertices of degree 4, and all other vertices of degree 3. Find `|V|`.*
   - **Sol:** Let remaining vertices = `x`. `3(4) + 3x = 2(21) = 42` → `3x = 30` → `x = 10`. Total `|V| = 3 + 10 = 13`.

---

## 3. Special Types of Graphs & Applications

| Graph Family | Notation | Vertices `|V|` | Edges `|E|` | Degree Pattern | Key Property / Application |
| --- | --- | --- | --- | --- | --- |
| **Complete Graph** | `Kₙ` | `n` | `n(n − 1) / 2` | Every `deg = n − 1` | Every pair connected; mesh network |
| **`k`-Regular Graph** | — | `n` | `kn / 2` | Every `deg = k` | Needs `kn` even; `Kₙ` is `(n-1)`-regular |
| **Cycle Graph** | `Cₙ` (`n ≥ 3`) | `n` | `n` | Every `deg = 2` | Closed ring topology |
| **Wheel Graph** | `Wₙ` (`n ≥ 3`) | `n + 1` | `2n` | Hub `= n`, rim `= 3` | `Cₙ` + central hub; star-ring resilience |
| **`n`-Cube (Hypercube)** | `Qₙ` | `2ⁿ` | `n · 2ⁿ⁻¹` | Every `deg = n` | Parallel processor interconnects; Gray code |
| **Complete Bipartite** | `K_{m,n}` | `m + n` | `m · n` | `m` of deg `n`; `n` of deg `m` | Job-applicant matching; `K_{1,n}` is a Star |

### Bipartite Graphs — Essential Theorem
- A simple graph `G` is **bipartite** if `V` can be partitioned into two disjoint sets `V₁, V₂` such that **every edge connects a vertex in `V₁` to one in `V₂`** (no edges inside `V₁` or inside `V₂`).
- **Characterization Theorem:** *A graph is bipartite **if and only if** it contains **NO odd-length cycles*** (i.e., it is 2-colorable).
  - *Examples:* `C₄, C₆, Qₙ`, and all **Trees** are bipartite; `K₃` and `C₅` are **not** bipartite.

---

## 4. Subgraphs, Operations & Complement

- **Subgraph `H = (W, F)` of `G = (V, E)`:** `W ⊆ V` and `F ⊆ E`.
- **Spanning Subgraph:** Contains **all vertices** of `G` (`W = V`).
- **Induced Subgraph `G[W]`:** Contains all edges of `G` whose both endpoints lie in `W`.
- **Complement `G̅` of a simple graph `G`:** Same vertex set `V`; two vertices are adjacent in `G̅` **iff** they are NOT adjacent in `G`.
  - **Identity:** `|E(G)| + |E(G̅)| = n(n − 1) / 2`, and `deg_{G̅}(v) = (n − 1) − deg_G(v)`.
- **Union `G₁ ∪ G₂`:** `(V₁ ∪ V₂, E₁ ∪ E₂)`.

---

## 5. Matrix Representations (With Worked Example)

Consider undirected graph `G` with `V = {v₁, v₂, v₃, v₄}` and 4 edges:
`e₁ = {v₁, v₂}`, `e₂ = {v₂, v₃}`, `e₃ = {v₃, v₄}`, `e₄ = {v₁, v₃}`.

### A. Adjacency Matrix `A` (`n × n`, Vertex × Vertex)
Entry `aᵢⱼ =` number of edges between `vᵢ` and `vⱼ` (`0` or `1` for simple graphs).

| `A` | `v₁` | `v₂` | `v₃` | `v₄` | Row Sum = `deg(v)` |
| --- | --- | --- | --- | --- | --- |
| **`v₁`** | 0 | 1 | 1 | 0 | **2** |
| **`v₂`** | 1 | 0 | 1 | 0 | **2** |
| **`v₃`** | 1 | 1 | 0 | 1 | **3** |
| **`v₄`** | 0 | 0 | 1 | 0 | **1** |

- **Elementary Results for Adjacency Matrix `A`:**
  1. For undirected graphs, `A` is **symmetric** (`A = Aᵀ`).
  2. For simple graphs, all main-diagonal entries are `0` (no self-loops).
  3. Sum of entries in row `i` (or column `i`) equals `deg(vᵢ)` (for digraphs: row sum = `deg⁺`, col sum = `deg⁻`).
  4. **Walk Counting Theorem:** The `(i, j)` entry of **`Aᵏ`** equals the exact number of walks of length `k` from `vᵢ` to `vⱼ`.

### B. Incidence Matrix `M` (`n × m`, Vertex × Edge)
Entry `mᵢⱼ = 1` if edge `eⱼ` is incident with vertex `vᵢ`, else `0`.

| `M` | `e₁{v₁,v₂}` | `e₂{v₂,v₃}` | `e₃{v₃,v₄}` | `e₄{v₁,v₃}` | Row Sum = `deg(v)` |
| --- | --- | --- | --- | --- | --- |
| **`v₁`** | 1 | 0 | 0 | 1 | **2** |
| **`v₂`** | 1 | 1 | 0 | 0 | **2** |
| **`v₃`** | 0 | 1 | 1 | 1 | **3** |
| **`v₄`** | 0 | 0 | 1 | 0 | **1** |

### Comparison: Adjacency Matrix vs Incidence Matrix

| Property | Adjacency Matrix (`A`) | Incidence Matrix (`M`) |
| --- | --- | --- |
| **Dimensions** | `|V| × |V|` (square) | `|V| × |E|` (rectangular) |
| **Column Sum** | Equals `deg(vⱼ)` | Always **`2`** (for non-loop undirected edges) |
| **Row Sum** | Equals `deg(vᵢ)` | Equals `deg(vᵢ)` |
| **Handles parallel edges?** | Uses integers `> 1` | Identical columns represent parallel edges |
| **Space Complexity** | `O(V²)` | `O(V · E)` |
""",
    },

    # =========================================================================
    # 5. GRAPH THEORY — UNIT 2
    # =========================================================================
    {
        "id": "note-math-u2",
        "subjectId": "sub-math",
        "unitId": "sub-math-u2",
        "title": "Graph Theory Unit 2: Isomorphism, Connectedness, Cut-Sets & Trees",
        "sourceType": "exam_cheat_sheet",
        "isPinned": False,
        "markdownBody": """# Graph Theory — Unit 2: Isomorphism, Connectedness, Cut-Sets & Trees

## 1. Graph Isomorphism & Invariants

Two simple graphs `G₁ = (V₁, E₁)` and `G₂ = (V₂, E₂)` are **isomorphic (`G₁ ≅ G₂`)** if there exists a **bijection** (one-to-one and onto function) `f: V₁ → V₂` that preserves adjacency:
> `{u, v} ∈ E₁` **if and only if** `{f(u), f(v)} ∈ E₂`.

Intuitively, two isomorphic graphs have the **exact same structure**, merely drawn differently or with renamed vertices.

### Graph Invariants (Necessary Conditions Checklist)
If **even ONE invariant differs**, `G₁` and `G₂` are **NOT isomorphic**!
1. Same number of vertices (`|V₁| = |V₂|`).
2. Same number of edges (`|E₁| = |E₂|`).
3. Same sorted **degree sequence** (e.g., `(3, 3, 2, 2, 2)`).
4. Same number of cycles of each length `k` (e.g., triangles `C₃`, squares `C₄`).
5. Same connectedness / number of connected components & same bipartiteness.

> **Exam Trap:** Matching invariants are **necessary, NOT sufficient**! Example: two 6-vertex 2-regular graphs — a single hexagon `C₆` vs two disjoint triangles `C₃ ∪ C₃` — have the same `|V|=6`, `|E|=6`, and degree sequence `(2,2,2,2,2,2)`, yet are **NOT isomorphic** (one is connected with no `C₃`, the other is disconnected with two `C₃`s). To **prove** isomorphism, you must explicitly exhibit the bijection `f` and verify adjacency (or identical relabeled adjacency matrices).

---

## 2. Walk, Trail, Path, Circuit & Cycle Comparison

| Concept | Definition | Repeated Vertices? | Repeated Edges? | Start = End? |
| --- | --- | --- | --- | --- |
| **Walk** | Alternating vertex-edge sequence `v₀, e₁, v₁, ..., vₖ` | Allowed | Allowed | Open (`v₀ ≠ vₖ`) or Closed (`v₀ = vₖ`) |
| **Trail** | Walk with **no repeated edges** | Allowed | **NO** | Open |
| **Circuit (Closed Trail)** | Closed trail of length `≥ 1` | Allowed | **NO** | **YES** (`v₀ = vₖ`) |
| **Path (Simple Path)** | Walk with **no repeated vertices** (automatically no repeated edges) | **NO** | **NO** | Open (`v₀ ≠ vₖ`) |
| **Cycle** | Closed path of length `≥ 3` (`v₀ = vₖ`, all internal vertices distinct) | **NO** (except `v₀ = vₖ`) | **NO** | **YES** (`v₀ = vₖ`) |

- **Length** of a walk/path/cycle = number of **edges** traversed.
- **Worked Example** on a graph with triangle `A–B–C–A` and tail `C–D`:
  - `A → B → C → A → B`: **Walk** (repeats edge `AB` and vertices `A, B`)
  - `D → C → A → B → C`: **Trail** (repeats vertex `C`, no repeated edge)
  - `A → B → C → D`: **Path** of length 3 (all vertices distinct)
  - `A → B → C → A`: **Cycle** of length 3 (`C₃`)

---

## 3. Connectedness, Cut-Vertices, Bridges & Connectivity

- **Connected Graph:** There exists a path between **every pair** of vertices.
- **Connected Component:** A maximal connected subgraph; let `c(G)` be the number of components (`G` is connected iff `c(G) = 1`).
- **Directed Graphs:**
  - **Strongly Connected:** Directed path exists from `u` to `v` AND from `v` to `u` for all pairs.
  - **Weakly Connected:** The underlying undirected graph (ignoring arrow directions) is connected.

### Cut Elements & Whitney's Inequality

| Concept | Symbol / Name | Definition | Key Characterization |
| --- | --- | --- | --- |
| **Cut-Edge (Bridge)** | `e` | Single edge whose removal increases `c(G)` (`c(G − e) > c(G)`) | **`e` is a bridge iff `e` lies on NO cycle of `G`** |
| **Cut-Vertex (Articulation Point)** | `v` | Single vertex whose removal (with incident edges) increases `c(G)` | A graph with no cut-vertex is **non-separable** (2-connected) |
| **Cut-Set (Edge Cut)** | `S ⊆ E` | Minimal set of edges whose removal disconnects `G` | Every spanning tree shares at least 1 edge with every cut-set |
| **Vertex Connectivity** | `κ(G)` | Minimum vertices to remove to disconnect `G` (or leave 1 vertex) | `κ(Kₙ) = n − 1`; `κ(Tree) = 1` |
| **Edge Connectivity** | `λ(G)` | Minimum edges to remove to disconnect `G` | `λ(G) = 1` iff `G` has a bridge |

> **Whitney's Theorem (Must Memorize):**
> For every simple graph `G`:
> **`0 ≤ κ(G) ≤ λ(G) ≤ δ(G)`**
> *(Vertex connectivity ≤ Edge connectivity ≤ Minimum vertex degree)*

#### Worked Example: Connectivity of Two Triangles Sharing One Vertex (`bowtie` graph)
- Vertices: `{a, b, c, d, e}` with triangles `{a,b,c}` and `{c,d,e}`.
- `δ(G) = 2` (vertices `a,b,d,e` have degree 2; `c` has degree 4).
- Removing **vertex `c`** splits the graph into `{a,b}` and `{d,e}` → `c` is a **cut-vertex**, so **`κ(G) = 1`**.
- Every edge lies on a triangle (a cycle) → **no bridge**, so `λ(G) > 1`. Removing edges `{a,c}` and `{b,c}` disconnects `{a,b}` → **`λ(G) = 2`**.
- Check Whitney: `κ(G) = 1 ≤ λ(G) = 2 ≤ δ(G) = 2`. Verified!

---

## 4. Trees: Definitions, Theorems & Center

A **Tree `T`** is a **connected, acyclic** undirected graph. A **Forest** is a disjoint union of trees (an acyclic graph).

### Equivalent Characterizations of a Tree (on `n` Vertices)
Any ONE of these statements implies all the others:
1. `T` is connected and has **no cycles**.
2. `T` is connected and has exactly **`|E| = n − 1` edges**.
3. `T` is acyclic and has exactly **`|E| = n − 1` edges**.
4. There is a **unique simple path** between every pair of distinct vertices in `T`.
5. `T` is **minimally connected** (removing ANY edge disconnects `T` — every edge is a bridge!).
6. `T` is **maximally acyclic** (adding ANY new edge creates exactly one unique cycle).

- **Forest Formula:** A forest with `n` vertices and `k` connected components has exactly **`|E| = n − k` edges**.
- **Leaf Theorem:** Every tree with `n ≥ 2` vertices has **at least two pendant vertices (leaves, `deg = 1`)**.

### Eccentricity, Radius, Diameter & Center of a Tree
- **Distance `d(u, v)`:** Length of shortest path between `u` and `v`.
- **Eccentricity `e(v)`:** `max_{u ∈ V} d(v, u)` (distance from `v` to its farthest vertex).
- **Radius `r(G)`:** `min_{v ∈ V} e(v)`.
- **Diameter `d(G)`:** `max_{v ∈ V} e(v)` (longest shortest path in `G`).
- **Center of `G`:** Set of all vertices with minimum eccentricity (`e(v) = r(G)`).
- **Theorem:** *Every tree has either **1 center vertex** (unicentral) or **2 adjacent center vertices** (bicentral).*

#### Worked Example: Path Tree `P₅`: `v₁ — v₂ — v₃ — v₄ — v₅`
- Eccentricities: `e(v₁) = 4`, `e(v₂) = 3`, `e(v₃) = 2`, `e(v₄) = 3`, `e(v₅) = 4`.
- **Radius `r = 2`**, **Diameter `d = 4`**, **Center = `{v₃}`**.

---

## 5. Rooted Trees & Binary Trees

- **Rooted Tree:** One vertex is designated the **root** (level 0); every other vertex has a unique **parent** and zero or more **children**.
  - **Level (depth) of `v`:** Path length from root to `v`.
  - **Height `h` of tree:** Maximum level of any leaf.
  - **Internal vertex:** Has at least one child; **Leaf:** Has no children.
- **Binary Tree:** Ordered rooted tree where every vertex has **at most 2 children** (Left child and Right child).

### Binary Tree Quantitative Formulas (Exam Favorites)

| Property | Formula |
| --- | --- |
| Max nodes at level `i` (root at `i = 0`) | `2ⁱ` |
| Max total nodes in binary tree of height `h` | `2ʰ⁺¹ − 1` |
| Min height of binary tree with `n` nodes | `⌊log₂ n⌋` |
| **Full (Strict) Binary Tree** (every internal node has 0 or 2 children) | Leaves `L = I + 1`; Total nodes `n = 2I + 1 = 2L − 1` |
| **Full `m`-ary Tree** with `I` internal vertices | `n = mI + 1`, Leaves `L = (m − 1)I + 1` |

### Binary Tree Traversals (Worked Example)
Consider binary tree with root **`A`**, left child **`B`** (children `D, E`), right child **`C`** (right child `F`):

| Traversal | Visiting Order | Output on Example Tree | Key Application |
| --- | --- | --- | --- |
| **Preorder** | **Root → Left → Right** (`NLR`) | `A, B, D, E, C, F` | Prefix expression, copying a tree |
| **Inorder** | **Left → Root → Right** (`LNR`) | `D, B, E, A, C, F` | Sorted order in a Binary Search Tree (BST) |
| **Postorder** | **Left → Right → Root** (`LRN`) | `D, E, B, F, C, A` | Postfix expression, deleting/freeing a tree |
""",
    },

    # =========================================================================
    # 6. GRAPH THEORY — UNIT 3
    # =========================================================================
    {
        "id": "note-math-u3",
        "subjectId": "sub-math",
        "unitId": "sub-math-u3",
        "title": "Graph Theory Unit 3: Graph Algorithms — BFS, DFS, MST & Dijkstra",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": """# Graph Theory — Unit 3: Graph Algorithms — BFS, DFS, MST & Dijkstra

## 1. Graph Traversal: BFS vs DFS

### A. Breadth-First Search (BFS)
Explores the graph **level by level** (all distance-1 neighbors first, then distance-2, etc.) using a **FIFO Queue**.

**Algorithm Steps:**
1. Mark start vertex `s` as visited, set `dist[s] = 0`, and `enqueue(s)`.
2. While Queue is not empty:
   - Dequeue vertex `u`.
   - For each unvisited neighbor `v` of `u`: mark `v` visited, record tree edge `(u, v)`, set `dist[v] = dist[u] + 1`, and `enqueue(v)`.

#### Worked BFS Trace
Graph edges: `A–B, A–C, B–D, B–E, C–F, E–F`. Start at **`A`** (visit neighbors alphabetically):

| Step | Dequeued | Newly Visited & Enqueued | Queue State (Front → Rear) | BFS Tree Edges |
| --- | --- | --- | --- | --- |
| Init | — | `A` | `[A]` | — |
| 1 | `A` | `B, C` | `[B, C]` | `(A,B), (A,C)` |
| 2 | `B` | `D, E` | `[C, D, E]` | `(B,D), (B,E)` |
| 3 | `C` | `F` | `[D, E, F]` | `(C,F)` |
| 4–6 | `D, E, F` | *(none unvisited)* | `[]` | Done! |

- **BFS Order:** `A → B → C → D → E → F`
- **Shortest Unweighted Distances from `A`:** `A:0, B:1, C:1, D:2, E:2, F:2`.

### B. Depth-First Search (DFS)
Explores **as deep as possible** along each branch before **backtracking**, using a **LIFO Stack** (or recursion).

**Worked DFS Trace** on the same graph starting at `A` (alphabetical neighbor choice):
1. Visit `A` → go to `B` → go to `D` (dead end, backtrack to `B`) → go to `E` → go to `F` → go to `C` (all neighbors of `C` visited, backtrack all the way to `A`).
- **DFS Order:** `A → B → D → E → F → C`
- **DFS Spanning Tree Edges:** `(A,B), (B,D), (B,E), (E,F), (F,C)` (note `(A,C)` is a back-edge indicating a cycle!).

### BFS vs DFS Exam Comparison

| Feature | Breadth-First Search (BFS) | Depth-First Search (DFS) |
| --- | --- | --- |
| **Data Structure** | **Queue (FIFO)** | **Stack (LIFO)** / Recursion |
| **Time Complexity** | `O(V + E)` (Adj. List) / `O(V²)` (Matrix) | `O(V + E)` (Adj. List) / `O(V²)` (Matrix) |
| **Shortest Path (Unweighted)?** | **YES** (guaranteed minimum hops) | **NO** |
| **Key Applications** | Shortest unweighted path, bipartite check, peer-to-peer broadcast, web crawling | Cycle detection, topological sorting, finding bridges/cut-vertices, maze/puzzle solving |

---

## 2. Spanning Trees & Minimum Spanning Tree (MST)

- **Spanning Tree of connected graph `G`:** A subgraph `T` that:
  1. Includes **ALL `n` vertices** of `G`,
  2. Is **connected and acyclic** (a tree),
  3. Has exactly **`n − 1` edges**.
- **Cayley's Formula:** The complete graph `Kₙ` has `nⁿ⁻²` labeled spanning trees (e.g., `K₄` has `4² = 16` spanning trees).
- **Minimum Spanning Tree (MST):** For a connected **weighted** graph, a spanning tree whose **sum of edge weights is minimum**.

---

## 3. Kruskal's Algorithm (Edge-Based Greedy MST)

**Strategy:** Sort **all edges globally** in non-decreasing order of weight. Repeatedly pick the lightest edge that **does NOT form a cycle** with already chosen edges, until **`n − 1` edges** are selected.

- **Time Complexity:** `O(E log E)` (dominated by sorting edges; cycle check uses Disjoint-Set / Union-Find).

### Worked Example (Used for BOTH Kruskal's & Prim's!)
6-vertex weighted graph (`n = 6`, so MST needs **`5` edges**):
Edges: `(A,B)=4`, `(A,C)=2`, `(B,C)=1`, `(B,D)=5`, `(C,D)=8`, `(C,E)=10`, `(D,E)=2`, `(D,F)=6`, `(E,F)=3`.

| Sorted Edge | Weight | Forms Cycle? | Decision | Running MST Weight |
| --- | --- | --- | --- | --- |
| `(B, C)` | 1 | No | **ADD** (1/5) | 1 |
| `(A, C)` | 2 | No | **ADD** (2/5) | 3 |
| `(D, E)` | 2 | No | **ADD** (3/5) | 5 |
| `(E, F)` | 3 | No | **ADD** (4/5) | 8 |
| `(A, B)` | 4 | **YES** (`A–C–B–A`) | **REJECT** | 8 |
| `(B, D)` | 5 | No | **ADD** (5/5) | **13 (STOP!)** |

- **MST Edges:** `{(B,C), (A,C), (D,E), (E,F), (B,D)}` → **Total Weight = `13`**.

---

## 4. Prim's Algorithm (Vertex-Cut Greedy MST)

**Strategy:** Start from any single vertex `s` in tree set `U = {s}`. At each step, add the **minimum-weight edge crossing the cut** between `U` and `V − U` (one endpoint in `U`, one outside `U`) until `|U| = n`.

- **Time Complexity:** `O(V²)` with adjacency matrix, or `O(E log V)` with binary min-heap.

### Worked Prim's Trace on the Same Graph (Starting at `A`)

| Step | Vertices in Tree (`U`) | Candidate Crossing Edges (Weight) | Chosen Min Edge | Running Weight |
| --- | --- | --- | --- | --- |
| 1 | `{A}` | `(A,C)=2, (A,B)=4` | **`(A, C) = 2`** | 2 |
| 2 | `{A, C}` | `(C,B)=1, (A,B)=4, (C,D)=8, (C,E)=10` | **`(C, B) = 1`** | 3 |
| 3 | `{A, C, B}` | `(B,D)=5, (C,D)=8, (C,E)=10` | **`(B, D) = 5`** | 8 |
| 4 | `{A, C, B, D}` | `(D,E)=2, (D,F)=6, (C,E)=10` | **`(D, E) = 2`** | 10 |
| 5 | `{A, C, B, D, E}` | `(E,F)=3, (D,F)=6` | **`(E, F) = 3`** | **13 (DONE!)** |

### Kruskal's vs Prim's Comparison

| Criterion | Kruskal's Algorithm | Prim's Algorithm |
| --- | --- | --- |
| **Growth Pattern** | Grows a **forest** of components that merge | Grows a **single connected tree** from root |
| **Selection Rule** | Global minimum-weight acyclic edge | Minimum-weight edge adjacent to current tree |
| **Best Suited For** | **Sparse graphs** (`E ≈ V`) | **Dense graphs** (`E ≈ V²`) |
| **Disconnected Graphs?** | Produces a Minimum Spanning **Forest** | Only covers the starting vertex's component |

---

## 5. Dijkstra's Single-Source Shortest Path Algorithm

Finds the **minimum-weight path** from a single source `s` to **every other vertex** in a weighted graph with **non-negative edge weights (`w(u,v) ≥ 0`)**.

### Algorithm Steps
1. Initialize `dist[s] = 0` and `dist[v] = ∞` for all `v ≠ s`; visited set `S = ∅`.
2. Repeat `|V|` times:
   - Pick unvisited vertex `u ∉ S` with the **smallest `dist[u]`**; add `u` to `S`.
   - **Relax** every outgoing edge `(u, v)` with weight `w(u, v)`:
     `if dist[u] + w(u, v) < dist[v]:  dist[v] = dist[u] + w(u, v)`
- **Time Complexity:** `O(V²)` (array/matrix) or `O((V + E) log V)` (priority queue).

### Worked Dijkstra Example
Directed weighted graph on `{A, B, C, D, E}` starting at **`A`**:
Edges: `A→B(4), A→C(2), C→B(1), B→D(5), C→D(8), C→E(10), D→E(2)`.

| Iteration | Finalized `u` | `dist[A]` | `dist[B]` | `dist[C]` | `dist[D]` | `dist[E]` | Relaxations Performed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | — | **0** | `∞` | `∞` | `∞` | `∞` | Source `A = 0` |
| 1 | **`A` (0)** | **0** | `4 (A)` | `2 (A)` | `∞` | `∞` | `B←4, C←2` |
| 2 | **`C` (2)** | **0** | **`3 (C)`** | **2** | `10 (C)` | `12 (C)` | `2+1=3 < 4` updates `B`; `D←10, E←12` |
| 3 | **`B` (3)** | **0** | **3** | **2** | **`8 (B)`** | `12 (C)` | `3+5=8 < 10` updates `D` |
| 4 | **`D` (8)** | **0** | **3** | **2** | **8** | **`10 (D)`** | `8+2=10 < 12` updates `E` |
| 5 | **`E` (10)** | **0** | **3** | **2** | **8** | **10** | Done! |

- **Shortest Path `A → E`:** `A → C → B → D → E` with total weight **`2 + 1 + 5 + 2 = 10`**.

### Why Dijkstra Fails With Negative Edge Weights
Once Dijkstra finalizes vertex `u` into set `S`, it assumes **no future detour can ever yield a shorter distance** because adding any non-negative edge can only increase or preserve total cost.
- **Counterexample:** `A → B (weight 2)`, `A → C (weight 5)`, `C → B (weight -10)`.
  - Dijkstra immediately finalizes `B` at `dist = 2` (before inspecting `C`), missing the true shorter path `A → C → B` of cost `5 + (-10) = -5`!
- **Fix for negative weights:** Use the **Bellman-Ford Algorithm** (`O(VE)`).
""",
    },

    # =========================================================================
    # 7. GRAPH THEORY — UNIT 4
    # =========================================================================
    {
        "id": "note-math-u4",
        "subjectId": "sub-math",
        "unitId": "sub-math-u4",
        "title": "Graph Theory Unit 4: Graph Databases & Introduction to Neo4j",
        "sourceType": "exam_cheat_sheet",
        "isPinned": False,
        "markdownBody": """# Graph Theory — Unit 4: Graph Databases & Introduction to Neo4j

## 1. Why Graph Databases? (The JOIN Problem in RDBMS)

Traditional Relational Databases (RDBMS like MySQL/Oracle) store entities in rigid tables and represent relationships indirectly via **Foreign Keys** and **Join Tables**.
- For 1-hop queries, SQL `JOIN`s work fine.
- For **deep multi-hop relationship queries** (e.g., *"Find friends-of-friends-of-friends who bought the same book"* — 4 to 6 hops), RDBMS must perform repeated **index lookups and expensive multi-table `JOIN`s** whose latency grows **exponentially** with hop depth and dataset size.
- **Graph Databases** treat **relationships as first-class stored citizens** using **Index-Free Adjacency**: every node stores direct physical pointers to its adjacent relationships/nodes. Traversing a hop is an **`O(1)` pointer chase** independent of total database size!

### RDBMS vs Native Graph Database Comparison

| Dimension | Relational Database (RDBMS) | Native Graph Database (e.g., Neo4j) |
| --- | --- | --- |
| **Data Model** | Tables, Rows, Columns, Foreign Keys | **Nodes, Relationships, Labels, Properties** |
| **Schema** | Rigid, predefined schema (migrations costly) | **Schema-optional / Flexible** (agile evolution) |
| **Multi-Hop Queries** | Multiple `JOIN`s — degrades sharply at depth 3+ | **Index-Free Adjacency** — constant `O(1)` per hop |
| **Query Language** | SQL (imperative joins) | **Cypher** (declarative ASCII-art pattern matching) |
| **Ideal Workload** | Tabular ledgers, accounting, fixed ERP reports | Social networks, fraud rings, recommendations, routing |

---

## 2. The Labeled Property Graph (LPG) Model

A Graph Database (specifically Neo4j) stores information using **four core building blocks**:

1. **Nodes (Vertices):** Represent discrete **entities** (e.g., a Student, Course, Product, Bank Account).
2. **Labels:** Named tags that group nodes into roles/categories (e.g., `:Student`, `:Teacher`, `:Subject`). A single node can carry **multiple labels** (`:Person:Student`).
3. **Relationships (Edges):** Connect two nodes. Every relationship:
   - Has a **Direction** (`startNode → endNode`),
   - Has a **Type** (name, e.g., `[:ENROLLED_IN]`, `[:FRIENDS_WITH]`, `[:BOUGHT]`),
   - Can be traversed in **either direction** at query time with equal speed!
4. **Properties:** Key-value pairs (`{name: "Aarav", semester: 1}`) attached to **both Nodes AND Relationships** (e.g., `[:ENROLLED_IN {year: 2026, grade: "A"}]`).

```text
(:Student {name: "Riya", roll: 12}) -[:ENROLLED_IN {sem: 1}]-> (:Subject {code: "MTC-111-TH", title: "Graph Theory"})
```

---

## 3. Introduction to Neo4j Architecture

**Neo4j** is the world's leading open-source **Native Graph Database** (written in Java/Scala).

### Key Features of Neo4j
- **Native Graph Storage & Processing:** Stores nodes and relationships directly as linked record stores (not layered on top of SQL tables or JSON documents), guaranteeing true **Index-Free Adjacency**.
- **Full ACID Compliance:** Supports Atomic, Consistent, Isolated, Durable transactions — safe for banking and enterprise systems.
- **Cypher Query Language (CQL):** Human-readable, declarative query language using intuitive ASCII-art graph patterns.
- **Ecosystem Tools:** Neo4j Desktop, Neo4j AuraDB (cloud), Neo4j Browser (interactive visual graph explorer), Bolt binary protocol, and Graph Data Science (GDS) library (built-in BFS, DFS, Dijkstra, PageRank, Community Detection!).

---

## 4. Essential Cypher Query Language (CQL) Syntax & Worked Examples

### Pattern Syntax Cheat Sheet
- Node: `(n)` or `(s:Student {name: "Aarav"})`
- Outgoing Relationship: `(a)-[:KNOWS]->(b)`
- Incoming Relationship: `(a)<-[:KNOWS]-(b)`
- Undirected Relationship: `(a)-[:KNOWS]-(b)`
- Variable-length (1 to 3 hops): `(a)-[:KNOWS*1..3]->(b)`

### Core Clauses with Examples

#### 1. `CREATE` — Insert Nodes and Relationships
```cypher
CREATE (s:Student {name: "Aarav", branch: "BCA Science"})
CREATE (c:Course {code: "MTC-111-TH", title: "Graph Theory"})
CREATE (s)-[:STUDIES {semester: 1}]->(c);
```

#### 2. `MATCH`, `WHERE` & `RETURN` — Query & Filter Patterns
```cypher
// Find all BCA Science students enrolled in Graph Theory
MATCH (s:Student)-[r:STUDIES]->(c:Course)
WHERE s.branch = "BCA Science" AND c.code = "MTC-111-TH"
RETURN s.name AS StudentName, r.semester AS Sem;
```

#### 3. Multi-Hop Recommendation Query (Friends-of-Friends)
```cypher
// Suggest people who are friends of Aarav's friends, but not yet Aarav's friend
MATCH (me:Student {name: "Aarav"})-[:FRIEND]-(f)-[:FRIEND]-(fof:Student)
WHERE NOT (me)-[:FRIEND]-(fof) AND me <> fof
RETURN fof.name AS SuggestedFriend, COUNT(f) AS MutualFriends
ORDER BY MutualFriends DESC
LIMIT 5;
```

#### 4. `SET`, `MERGE` & `DETACH DELETE` — Update & Clean Up
```cypher
// Update a property
MATCH (s:Student {name: "Aarav"})
SET s.cgpa = 9.2
RETURN s;

// MERGE = Match if exists, else Create (prevents duplicates!)
MERGE (c:Course {code: "ELC-113-TH"})
ON CREATE SET c.title = "Digital Electronics";

// Delete a node AND all its connected relationships
MATCH (s:Student {name: "TestUser"})
DETACH DELETE s;
```

---

## 5. High-Impact Real-World Use Cases

| Domain | Graph Structure | Query Solved Effortlessly by Neo4j |
| --- | --- | --- |
| **Social Networks** | `(:User)-[:FOLLOWS / :FRIEND]->(:User)` | Mutual friends, shortest degree of separation, influencer centrality |
| **Fraud Detection** | `(:Account)-[:TRANSFERS / :SHARES_IP / :USES_PHONE]->(...)` | Detecting circular money laundering rings & synthetic identity clusters in real time |
| **Recommendation Engines** | `(:Customer)-[:BOUGHT]->(:Product)` | *"Customers who bought X also bought Y"* (collaborative filtering in milliseconds) |
| **Knowledge Graphs & AI** | `(:Entity)-[:IS_A / :LOCATED_IN]->(:Entity)` | Google Knowledge Graph, semantic search, GraphRAG context retrieval |
| **Network & Supply Chain** | `(:Router / :Warehouse)-[:CONNECTED_TO {latency}]->(...)` | Impact analysis of a failed router/supplier, Dijkstra shortest delivery routing |
""",
    },

    # =========================================================================
    # 8. INDIAN KNOWLEDGE SYSTEM — MODULE 1
    # =========================================================================
    {
        "id": "note-iks-u1",
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u1",
        "title": "IKS Module 1: Introduction to Indian Knowledge System",
        "sourceType": "exam_cheat_sheet",
        "isPinned": False,
        "markdownBody": """# Indian Knowledge System — Module 1: Introduction to IKS

## 1. What is Indian Knowledge System (IKS)?

**Indian Knowledge System (IKS / *Bharatiya Jnana Parampara*)** is the vast, systematic, and living continuum of knowledge developed across the Indian subcontinent over millennia — spanning **science, mathematics, astronomy, medicine, linguistics, philosophy, engineering, architecture, arts, governance, ecology, and indigenous/tribal wisdom**.

- **Three Core Pillars of the Term "IKS":**
  1. **Indian (*Bharatiya*):** Rooted in the civilizational ethos and diverse regional/tribal communities of India (not confined to any single religion or language — encompasses Sanskrit, Pali, Prakrit, Tamil Sangam, Persian-Indian synthesis, and tribal oral traditions).
  2. **Knowledge (*Jnana*):** Tested, reasoned, experiential, and codified understanding — both theoretical (*Shastra*) and practical (*Prayoga / Kala*).
  3. **System (*Parampara / Vyavastha*):** Organized frameworks with explicit methods of inquiry (*Pramana*), structured pedagogy, and continuous intergenerational refinement.

---

## 2. Why Do We Need IKS Today? (NEP-2020 Vision)

1. **Cultural Rootedness & Identity:** Counteracts colonial intellectual alienation by reconnecting students with India's documented scientific and philosophical contributions.
2. **Holistic & Interdisciplinary Problem-Solving:** Unlike hyperspecialized modern silos, IKS integrates ethics, ecology, health, and technology (e.g., Ayurveda linking mind, diet, and environment).
3. **Sustainability & Climate Wisdom:** Traditional stepwells, sacred groves (*Devrai*), organic agriculture (*Vrikshayurveda*), and circular craft economies offer proven models for contemporary ecological crises.
4. **Scientific Innovation:** Modern fields actively draw on IKS — e.g., Panini's formal grammar inspiring Backus-Naur Form (BNF) & NLP, Yoga/Meditation in neuroscience, Pingala's binary prosody, and Ayurvedic phytochemistry.
5. **Preserving Endangered Knowledge:** Documents local, folk, and tribal ecological/medicinal traditions before they disappear.

---

## 3. Organization of IKS: Chaturdasha Vidyasthana (14 Abodes of Knowledge)

Classical Indian scholarship organizes foundational textual knowledge into **14 branches (*Chaturdasha Vidyasthana*)** — plus **4 applied *Upavedas*** (making **18 Vidyas** in total):

| Category | Count | Constituent Disciplines | Core Focus / Subject Matter |
| --- | --- | --- | --- |
| **1. Vedas** (*Shruti*) | **4** | **Rigveda, Yajurveda, Samaveda, Atharvaveda** | Foundational hymns, ritual science, sacred music, medicine & everyday sciences |
| **2. Vedangas** (Limbs of the Vedas) | **6** | **Shiksha** (Phonetics), **Kalpa** (Ritual & Sulba geometry), **Vyakarana** (Grammar — Panini), **Nirukta** (Etymology), **Chhandas** (Prosody/Metre — Pingala), **Jyotisha** (Astronomy & Calendrics) | Auxiliary sciences essential to decode, preserve, and apply Vedic texts accurately |
| **3. Upangas** (Subsidiary Disciplines) | **4** | **Purana** (History/Cosmology), **Nyaya** (Logic & Epistemology), **Mimamsa** (Textual Interpretation), **Dharmashastra** (Ethics, Law & Governance) | Philosophical reasoning, jurisprudence, civic duty, and cultural narratives |
| **+ Upavedas** (Applied Sciences) | **4** | **Ayurveda** (Medicine), **Dhanurveda** (Archery/Defense), **Gandharvaveda** (Music & Performing Arts), **Sthapatyaveda / Arthashastra** (Architecture & Economics) | Practical, vocational, and engineering applications (often grouped with the 64 *Kalas* — arts/crafts) |

### Four Structural Layers Inside Every Veda
1. **Samhita:** Collection of core hymns/mantras.
2. **Brahmana:** Prose manuals explaining procedures and applications.
3. **Aranyaka:** "Forest treatises" bridging ritual to symbolic contemplation.
4. **Upanishad (Vedanta):** Philosophical dialogues exploring ultimate reality (*Brahman*), self (*Atman*), and consciousness.

### Two Complementary Streams of IKS
- **Shastriya (Codified / Textual):** Formal Sanskrit/Pali/Prakrit/Tamil treatises with strict rules (e.g., *Aryabhatiya*, *Charaka Samhita*, *Arthashastra*, *Natyashastra*).
- **Laukika (Oral / Folk / Tribal):** Generationally transmitted practical wisdom in farming, ethnobotany, weaving, water harvesting, and metallurgy.

---

## 4. Historicity & Evolution of IKS

| Historical Phase | Approximate Era | Landmark Achievements & Institutions |
| --- | --- | --- |
| **Indus–Saraswati Civilization** | ~3300–1300 BCE | Grid-planned cities (Harappa, Mohenjo-daro, Dholavira), standardized weights, advanced sanitation, bronze lost-wax casting |
| **Vedic & Upanishadic Period** | ~1500–500 BCE | Four Vedas, *Sulba Sutras* (geometry), *Vedangas*, Upanishadic philosophy, rise of Buddhism & Jainism |
| **Classical Golden Age** | ~500 BCE–800 CE | Panini's *Ashtadhyayi*, Kautilya's *Arthashastra*, *Charaka* & *Sushruta Samhitas*, **Aryabhatta**, **Varahamihira**, **Brahmagupta**; world universities (**Takshashila, Nalanda, Vikramashila, Vallabhi**) |
| **Medieval Synthesis** | ~800–1750 CE | Bhaskaracharya II (*Lilavati*), **Kerala School of Mathematics** (Madhava's infinite series for `π`, sine, cosine), Zawar zinc distillation, Yunani-Ayurveda exchange, Bhakti-Sufi synthesis, **Sawai Jaisingh's** Jantar Mantar |
| **Modern & Contemporary Era** | 1750 CE–Present | Rediscovery of manuscripts (e.g., BORI Pune), modern pioneers (J. C. Bose, S. Ramanujan, P. C. Ray), NEP-2020 IKS mainstreaming |

---

## 5. Oral-to-Textual Transmission & Guru-Shishya Parampara

- **Oral Mastery First (*Shruti* = "that which is heard"):** For centuries before widespread writing on palm-leaf (*Talapatra*) and birch-bark (*Bhurjapatra*), Vedic texts were transmitted with near-zero textual corruption using algorithmic **error-checking recitation modes (*Pathas*)** — such as *Pada, Krama, Jata,* and *Ghana Patha* (which permute word sequences forward and backward like a biological checksum!).
- **Guru-Shishya Parampara & Gurukula:** Personalized residential mentorship emphasizing character, observation, hands-on apprenticeship, and lifelong curiosity rather than rote memorization.
- **Sutra–Bhashya–Vada Architecture:**
  - **Sutra:** Ultra-concise aphoristic formula designed for memory (like compressed pseudocode).
  - **Bhashya / Tika:** Detailed commentary unpacking the sutra for later generations.
  - **Vada (Debate Tradition):** Structured public intellectual dialogue (*Vada* for truth-seeking, *Jalpa*, *Vitanda*) demanding logical evidence (*Pramana*) rather than blind dogma.

---

## 6. Salient Holistic Features of IKS

1. **Integral Worldview (Material + Spiritual Balance):** Harmonizes the four *Purusharthas* — **Dharma** (ethics/duty), **Artha** (prosperity), **Kama** (aesthetic fulfillment), and **Moksha** (inner liberation).
2. **Ecological Harmony (*Panchamahabhuta*):** Views humans as part of Nature — composed of the same 5 elements (*Prithvi, Apas, Tejas, Vayu, Akasha*) — fostering reverence rather than exploitation.
3. **Pluralism & Open Inquiry:** Celebrates multiple valid perspectives (*"Ekam Sat Vipra Bahudha Vadanti"* — Truth is One, the wise speak of it in many ways), enabling both orthodox Vedic schools and materialist/heterodox schools to coexist and debate.
4. **Universal Well-Being:** Guided by *Vasudhaiva Kutumbakam* ("The world is one family") and *Sarve Bhavantu Sukhinah* ("May all beings be happy and healthy").
5. **Empirical + Rational Foundation:** Insists on direct observation (*Pratyaksha*) and logical inference (*Anumana*) alongside experiential verification.
""",
    },

    # =========================================================================
    # 9. INDIAN KNOWLEDGE SYSTEM — MODULE 2
    # =========================================================================
    {
        "id": "note-iks-u2",
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u2",
        "title": "IKS Module 2: Indian Philosophical Systems (Darshanas)",
        "sourceType": "exam_cheat_sheet",
        "isPinned": False,
        "markdownBody": """# Indian Knowledge System — Module 2: Indian Philosophical Systems (Darshanas)

## 1. Introduction: What is *Darshana*?

Unlike Western "philosophy" (love of wisdom), the Sanskrit term ***Darshana*** literally means **"direct vision / insight into the nature of reality."** Indian philosophical schools are built on:
- **Epistemology (*Pramana-shastra*):** How do we know what is true? Key *Pramanas* (means of valid knowledge) include:
  1. *Pratyaksha* (Direct sensory perception)
  2. *Anumana* (Logical inference)
  3. *Shabda* (Reliable verbal/scriptural testimony)
  4. *Upamana* (Comparison/analogy)
- **Classification — Astika vs Nastika:**
  - **Astika (Orthodox / Vedic):** Accepts the epistemic authority of the Vedas (**6 Schools / *Shad-Darshana***).
  - **Nastika (Heterodox / Non-Vedic):** Rejects the authority of the Vedas (**Charvaka/Lokayat, Buddhism, Jainism**).
  *(Note: Astika/Nastika is about Vedic authority — NOT simply belief in God! Early Samkhya and Mimamsa are Astika yet non-theistic.)*

---

## 2. Vedic Philosophy: The Six Orthodox Schools (*Shad-Darshana*)

The 6 *Astika* schools traditionally form **three complementary pairs**:

| Pair | School (*Darshana*) | Founder & Core Text | Core Metaphysics & Key Contribution |
| --- | --- | --- | --- |
| **1a** | **Nyaya** | Sage **Gautama** (*Nyaya Sutras*) | **Logic & Reasoning:** Accepts 4 *Pramanas* (*Pratyaksha, Anumana, Upamana, Shabda*); formalized a 5-step Indian syllogism (*Panchavayava*) and rules of valid debate. |
| **1b** | **Vaisheshika** | Sage **Kanada** (*Vaisheshika Sutras*) | **Atomic Realism:** Physical universe is composed of eternal indivisible atoms (**Paramanu / Anu**); categorizes all reality into 7 **Padarthas** (Substance, Quality, Action, Universality, Particularity, Inherence, Non-existence). |
| **2a** | **Samkhya** | Sage **Kapila** (*Samkhya Karika*) | **Strict Dualism & Evolution:** Reality has two eternal principles — **Purusha** (pure consciousness) and **Prakriti** (primordial matter/nature). Prakriti consists of 3 **Gunas**: *Sattva* (harmony), *Rajas* (activity), *Tamas* (inertia), evolving into **25 Tattvas**. |
| **2b** | **Yoga** | Sage **Patanjali** (*Yoga Sutras*) | **Applied Psychology & Discipline:** Practical counterpart of Samkhya. Defines Yoga as *Chitta Vritti Nirodha* (stilling fluctuations of the mind) via the **Ashtanga (8-Limbed) Path**: *Yama, Niyama, Asana, Pranayama, Pratyahara, Dharana, Dhyana, Samadhi*. |
| **3a** | **Purva Mimamsa** | Sage **Jaimini** (*Mimamsa Sutras*) | **Dharma & Hermeneutics:** Focuses on the earlier (*Karma-Kanda*) portion of the Vedas, duty (*Dharma*), linguistic analysis of sentences, and precise rules of textual interpretation. |
| **3b** | **Uttara Mimamsa (Vedanta)** | Sage **Badarayana** (*Brahma Sutras*) | **Ultimate Reality (*Brahman* & *Atman*):** Based on the Upanishads (*Jnana-Kanda*). Three major sub-schools: **(1) Advaita (Non-Dualism — Adi Shankaracharya):** *Atman = Brahman*, world is *Maya*; **(2) Vishishtadvaita (Qualified Non-Dualism — Ramanujacharya):** souls & world are real attributes of *Brahman*; **(3) Dvaita (Dualism — Madhvacharya):** *Brahman* (God) and individual souls (*Jiva*) are eternally distinct. |

---

## 3. Heterodox (*Nastika*) Philosophical Systems

### A. Lokayat / Charvaka Philosophy (Indian Materialism)
- **Attributed Founder:** Brihaspati (also associated with Charvaka). Name *Lokayat* means "prevalent among the people / worldly."
- **Epistemology:** Accepts **ONLY *Pratyaksha* (direct perception)** as valid knowledge; rejects inference (*Anumana*) and scriptural testimony (*Shabda*).
- **Metaphysics:** Recognizes only **4 material elements** (*Earth, Water, Fire, Air* — rejects *Akasha/Ether* because it cannot be directly perceived). Consciousness is merely an emergent byproduct of matter (like fermentation producing intoxication in molasses).
- **Ethics & Worldview:** Rejects God, immortal soul (*Atman*), karma, rebirth, and afterlife; advocates rational enjoyment of the present empirical life (*Artha* and *Kama*).

### B. Buddhist Philosophy
- **Founder:** **Siddhartha Gautama (The Buddha)** (6th–5th century BCE).
- **Core Doctrines:**
  - **Three Marks of Existence (*Trilakshana*):** *Anicca* (impermanence), *Dukkha* (suffering/unsatisfactoriness), *Anatta* (no permanent unchanging soul).
  - **Pratityasamutpada (Dependent Origination):** Everything arises in dependence on causes and conditions — nothing exists independently.
  - **Madhyama Marg (The Middle Way):** Avoids both extreme sensual indulgence and extreme self-mortification.
- **The Four Noble Truths (*Chatur Arya Satya*):**
  1. ***Dukkha:*** Life involves suffering and dissatisfaction.
  2. ***Samudaya:*** The root cause of suffering is craving/attachment (*Tanha / Trishna*) and ignorance.
  3. ***Nirodha:*** Suffering can end completely by eliminating craving (attaining ***Nirvana***).
  4. ***Magga:*** The path to end suffering is the **Noble Eightfold Path (*Ashtangika Marga*)**:
     *Right View, Right Intention, Right Speech, Right Action, Right Livelihood, Right Effort, Right Mindfulness, Right Concentration.*
- **Major Branches:** **Theravada / Hinayana** (Pali canon, individual *Arhat* ideal) and **Mahayana** (Sanskrit texts, universal compassion & *Bodhisattva* ideal, *Shunyata* of Nagarjuna).

### C. Jain Philosophy
- **Lineage:** 24 **Tirthankaras** (spiritual teachers), from Rishabhadeva (1st) to **Vardhamana Mahavira** (24th, 6th century BCE).
- **Core Metaphysics:** Universe is eternal and uncreated (no creator God); consists of living souls (***Jiva***) and non-living matter (***Ajiva***). Karma is subtle physical matter that binds to the soul; liberation (*Kevala Jnana / Moksha*) comes from shedding karmic particles.
- **Unique Epistemological Contributions:**
  - **Anekantavada (Doctrine of Many-Sided Reality):** Reality is complex and multifaceted — no single human viewpoint captures the whole truth (illustrated by the parable of the *Blind Men and the Elephant*).
  - **Syadvada (Sevenfold Conditional Predication):** Every statement is true only from a specific standpoint (*"Syat"* = "in some respect"), promoting intellectual humility and tolerance.
- **Triratna (Three Jewels of Liberation):** *Samyak Darshana* (Right Faith), *Samyak Jnana* (Right Knowledge), *Samyak Charitra* (Right Conduct).
- **Pancha Mahavrata (Five Great Vows):** **Ahimsa** (absolute non-violence — supreme principle), **Satya** (truth), **Asteya** (non-stealing), **Brahmacharya** (celibacy/restraint), **Aparigraha** (non-possessiveness).

---

## 4. Sufi–Bhakti Traditions (Medieval Devotional Synthesis)

From the 7th to 17th centuries CE, the **Bhakti** and **Sufi** movements democratized spirituality across India by emphasizing **direct personal love for the Divine**, **human equality**, rejection of caste/ritual elitism, and composition in **local vernacular languages** (Marathi, Hindi, Tamil, Punjabi, Urdu).

### A. The Bhakti Movement
- Originated in South India (**Alvars** — Vaishnava saints, and **Nayanars** — Shaiva saints) and spread across Maharashtra and North India.
- **Two Streams:**
  - **Nirguna Bhakti** (devotion to a formless, attribute-less Divine): **Sant Kabir** (critiqued both Hindu & Muslim orthodoxy), **Guru Nanak Dev** (founder of Sikhism), **Sant Ravidas**.
  - **Saguna Bhakti** (devotion to God with form/attributes): **Mirabai**, **Surdas**, **Tulsidas** (*Ramcharitmanas*), **Chaitanya Mahaprabhu**.
- **Maharashtra's Warkari Tradition:** **Sant Dnyaneshwar** (*Dnyaneshwari*), **Sant Namdev**, **Sant Eknath**, **Sant Tukaram** (*Abhangas*), **Sant Chokhamela** — championed social inclusivity and Pandharpur pilgrimage.

### B. The Sufi Tradition (*Tasawwuf*)
- Mystical dimension of Islam emphasizing inner purification, selfless love (*Ishq*) of God, music/poetry (*Sama / Qawwali*), charity (*Langar*), and spiritual union (*Fana* — dissolution of ego in the Divine).
- Organized into spiritual lineages (**Silsilas**) led by a master (**Pir / Murshid**) guiding disciples (**Murids**) at hospices (**Khanqahs**):
  - **Chishti Silsila** (most popular in India; embraced local music & poverty): **Khwaja Moinuddin Chishti** (Ajmer), **Baba Farid**, **Hazrat Nizamuddin Auliya** (Delhi), and his disciple **Amir Khusrau** (poet, musician, credited with Hindavi/Urdu poetry, Qawwali & sitar/tabla traditions).
  - **Suhrawardi, Qadiri, and Naqshbandi Silsilas.**

### Quick Revision Matrix: Comparing All Major Schools

| School | Astika / Nastika | Accepted Pramanas | Signature Concept |
| --- | --- | --- | --- |
| **Nyaya–Vaisheshika** | Astika | Perception, Inference, Analogy, Testimony | Logic Syllogism + Atomic Theory (*Paramanu*) |
| **Samkhya–Yoga** | Astika | Perception, Inference, Testimony | *Purusha–Prakriti* Dualism + *Ashtanga Yoga* |
| **Mimamsa–Vedanta** | Astika | Up to 6 Pramanas | Dharma/Hermeneutics + *Brahman–Atman* Unity |
| **Charvaka (Lokayat)** | Nastika | **Perception ONLY** | Strict Materialism (4 elements, no soul/karma) |
| **Buddhism** | Nastika | Perception, Inference | 4 Noble Truths, Eightfold Path, *Anicca / Anatta* |
| **Jainism** | Nastika | Perception, Inference, Testimony | *Anekantavada*, *Syadvada*, Supreme *Ahimsa* |
| **Sufi–Bhakti** | Devotional | Direct Mystic Experience (*Anubhava*) | Loving Devotion, Vernacular Poetry, Social Equality |
""",
    },

    # =========================================================================
    # 10. INDIAN KNOWLEDGE SYSTEM — MODULE 3
    # =========================================================================
    {
        "id": "note-iks-u3",
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u3",
        "title": "IKS Module 3: Ancient Indian Sciences, Medicine, Architecture, Textiles & Metallurgy",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": """# Indian Knowledge System — Module 3: Sciences, Medicine, Architecture, Textiles & Metallurgy

## 1. Astronomy & Mathematics

### Key Milestones in Ancient Indian Mathematics
- **Sulba Sutras (~800–500 BCE, Baudhayana & Apastamba):** Geometric manuals for Vedic fire altars containing the earliest verbal statement of the **Pythagorean Theorem**, value of `√2 ≈ 1.4142156`, and circle-squaring constructions.
- **Decimal Place-Value System & Zero (*Shunya*):** Perfected in India (Bakhshali manuscript, Aryabhatta's place-value notation, **Brahmagupta's *Brahmasphutasiddhanta* (628 CE)** giving complete arithmetic rules for zero and negative numbers). Transmitted via Arab scholars as "Hindu-Arabic numerals."
- **Pingala (*Chhandas Shastra*):** Binary system (*Laghu/Guru* syllables) and Pascal's triangle (*Meru Prastara*).
- **Bhaskaracharya II (12th c. CE):** Authored *Siddhanta Shiromani* (including *Lilavati* & *Bijaganita*) — early concepts of calculus (*Tatkalika Gati* — instantaneous motion).

### Three Pillar Astronomers (Prescribed Syllabus Focus)

| Astronomer | Era & Landmark Works | Breakthrough Scientific Contributions |
| --- | --- | --- |
| **Aryabhatta** | **476–550 CE** (Kusumapura / Patliputra); *Aryabhatiya* (written at age 23!) | Proposed **Earth rotates on its own axis** causing apparent westward motion of stars; gave **scientific cause of solar & lunar eclipses** (Earth's and Moon's shadows, rejecting Rahu/Ketu); calculated **`π ≈ 3.1416`** (`62832/20000`) noting it is approximate (*asanna*); pioneered **Sine tables (*Ardha-jya*)**, sidereal year (`365.25858` days), and indeterminate equations (*Kuttaka*). |
| **Varahamihira** | **~505–587 CE** (Ujjain; one of Vikramaditya's *Navaratnas*); *Panchasiddhantika*, *Brihat Samhita* | Synthesized 5 astronomical treatises (*Surya, Romaka, Paulisa, Vasishtha, Paitamaha Siddhantas*); authored *Brihat Samhita* — a vast **scientific encyclopedia** covering planetary motion, meteorology/rainfall prediction, **hydrology (*Dakargala* — locating groundwater via termite mounds & plants)**, gemology, and architecture; contributed trigonometric identities (`sin²x + cos²x = 1`, half-angle formulas). |
| **Sawai Jaisingh II** | **1688–1743 CE** (Maharaja of Jaipur); *Zij-i-Muhammad Shahi* | Built **5 monumental masonry observatories (Jantar Mantar)** at **Delhi, Jaipur (UNESCO site), Ujjain, Mathura, and Varanasi** to eliminate brass-instrument wear/error; designed giant precision stone instruments: **Samrat Yantra** (world's largest sundial, accurate to **2 seconds**!), **Jai Prakash Yantra** (hemispherical sky map), **Rama Yantra**, and **Misra Yantra**; synthesized Indian (*Siddhanta*), Islamic (Ulugh Beg), and European telescopic astronomy. |

---

## 2. Traditional Medicine: Ayurveda & Yunani

### A. Ayurveda ("Science of Life" — *Ayus* + *Veda*)
- **Core Theory:** The human body mirrors the cosmos (*Panchamahabhuta* — 5 elements) and is governed by **Tridosha** (three physiological humors):
  - **Vata** (Air + Ether — movement, nervous system)
  - **Pitta** (Fire + Water — metabolism, digestion, transformation)
  - **Kapha** (Water + Earth — structure, immunity, lubrication)
  - Health (*Swasthya*) = dynamic equilibrium of *Doshas*, *Dhatus* (7 body tissues), *Malas* (wastes), and *Agni* (digestive fire).
- **Preventive Focus:** *Dinacharya* (daily regimen), *Ritucharya* (seasonal regimen), balanced diet (*Ahara*), and *Ashtanga Ayurveda* (8 medical specialties).

| Classical Text | Author | Core Specialization & Highlights |
| --- | --- | --- |
| **Charaka Samhita** | Acharya **Charaka** | **Internal Medicine (*Kayachikitsa*):** Disease diagnosis (*Nidana*), pharmacology (hundreds of herbs), preventive ethics (*Charaka Shapath* — medical oath predating modern clinical ethics), genetics/embryology. |
| **Sushruta Samhita** | Acharya **Sushruta** (*"Father of Surgery"*) | **Surgery (*Shalya Tantra*):** Describes **300+ surgical procedures** and **120+ surgical instruments** (forceps, scalpels, probes); world's earliest documented **Rhinoplasty (forehead-flap plastic surgery)**, cataract couching, fracture setting, and systematic human anatomical dissection. |

### B. Yunani (Unani) Medicine
- **Origin & Indian Synthesis:** Rooted in Greek medicine (**Hippocrates & Galen**), enriched by Arab-Persian scholars (**Al-Razi, Ibn Sina / Avicenna's *Canon of Medicine***), and institutionalized across medieval India (Delhi Sultanate, Mughals, Deccan courts) by incorporating indigenous Indian medicinal plants.
- **Core Theory — Four Humors (*Akhlat*):**
  1. **Dam** (Blood — Hot & Moist)
  2. **Balgham** (Phlegm — Cold & Moist)
  3. **Safra** (Yellow Bile — Hot & Dry)
  4. **Sauda** (Black Bile — Cold & Dry)
- **Key Concepts:** *Mizaj* (individual temperament), *Tabiyat* (body's self-healing power), and 6 Essential Lifestyle Factors (*Asbab-e-Sitta Zarooriya*: air, food/drink, activity/rest, sleep/wakefulness, psychic state, retention/evacuation). Modern Indian pioneer: **Hakim Ajmal Khan** (Tibbia College, Delhi).

---

## 3. Architecture & Urban Planning

1. **Indus–Saraswati Urban Planning (Harappa, Mohenjo-daro, Dholavira, Lothal):**
   - **Orthogonal grid streets** intersecting at 90°, divided into Citadel (upper town) and Lower Town.
   - **Standardized baked bricks** in exact **`1 : 2 : 4`** ratio (thickness : width : length).
   - **Covered underground brick drainage** with corbeled arches, household soak-pits, and inspection manholes — unmatched in the ancient world.
   - **Hydraulic Engineering:** **Great Bath** (waterproofed with natural bitumen/gypsum), **Lothal tidal dockyard**, and **Dholavira's** cascading stone rainwater reservoirs.
2. **Vastu Shastra & Temple Architecture:**
   - Science of harmonious spatial orientation (*Vastu Purusha Mandala*) maximizing natural ventilation, solar orientation, acoustics, and structural stability.
   - Three classical Indian temple styles: **Nagara** (North — curvilinear *Shikhara*, e.g., Khajuraho), **Dravida** (South — pyramidal *Vimana* & towering *Gopurams*, e.g., Brihadeeswarar), and **Vesara** (Deccan hybrid, e.g., Hoysala/Badami).
3. **Water Architecture — Stepwells (*Vav / Baoli*):**
   - Subterranean stepped stone structures harvesting monsoon groundwater and offering cool microclimates in arid Western India (e.g., **Rani ki Vav**, Patan; **Chand Baori**, Abhaneri).

---

## 4. Indian Textiles: Cotton, Silk, Weaving, Dyeing & Printing

India was the world's premier textile workshop until the 18th century:
- **Cotton & Dhaka Muslin (*Mulmul*):** Handspun ultra-fine cotton so sheer it was called *"woven air"* (an entire sari could pass through a finger ring); prized in Imperial Rome (Pliny lamented Rome's gold draining to India!).
- **Regional Silks & Handloom Mastery:**
  - **Paithani** (Maharashtra — interlocking tapestry weave with peacock/lotus motifs & gold *zari*),
  - **Banarasi** (brocade), **Kanjeevaram** (mulberry silk), **Patola** (Patan double-ikat), and indigenous wild **Vanya Silks** (*Tussar, Assam Golden Muga, Eri*).
- **Dyeing & Printing Chemistry:**
  - **Natural Dyes:** **Indigo (*Neel*)** for deep blue, **Madder root (*Manjistha*)** for red, **Turmeric (*Haldi*)** & pomegranate rind for yellow, myrobalan (*Harda*) for tannin base.
  - **Mordant Dyeing Breakthrough:** Indian dyers mastered chemical **mordants** (alum for red, fermented iron jaggery for black) that permanently bonded natural dyes to cellulose cotton fibers — a secret Europe struggled to copy for centuries!
  - **Techniques:** **Kalamkari** (pen-drawn/resist-dyed), **Bandhani / Leheriya** (tie-dye), and **Ajrakh / Bagru** (wooden block printing).

---

## 5. Ancient Indian Metallurgy: Copper, Iron, Bronze & Alloys

| Metal / Alloy | Historic Landmark / Site | Scientific & Technological Significance |
| --- | --- | --- |
| **Copper & Bronze** | Harappa, Mohenjo-daro, Chola Tamil Nadu | Mastered **Lost-Wax Casting (*Madhuchista Vidhana / Cire Perdue*)** — creating the 4,500-year-old *Dancing Girl* and iconic hollow/solid **Chola Nataraja bronzes** (copper-tin-lead alloys). |
| **Wootz Steel (*Ukku*)** | South India (Telangana, Karnataka, Tamil Nadu; ~300 BCE onward) | World's first **high-carbon crucible steel** (1–1.5% carbon) smelted in sealed clay crucibles; exported to West Asia to forge legendary ultra-sharp, flexible **"Damascus" swords** (modern microscopy reveals carbon nanotubes/cementite nanowires!). |
| **Zinc Distillation** | **Zawar Mines, Rajasthan** (world's earliest industrial zinc, ~12th c. CE & earlier) | Zinc boils at `907°C` (below smelting temp `1000°C`), turning into vapor that re-oxidizes instantly. Indian metallurgists invented **inverted downward-distillation clay retorts** condensing pure metallic zinc centuries before Europe (patented in Britain only in 1738!). Enabled golden **Brass (*Pital*)** and **Bidriware**. |
| **Corrosion-Resistant Iron** | **Iron Pillar of Delhi** (Mehrauli, 4th–5th c. CE, Gupta King Chandragupta II; `7.2 m` tall, `~6 tons`) | Constructed by **forge-welding** wrought iron lumps. Resists rust for 1,600+ years because of **high phosphorus (~0.25%), zero manganese/low sulfur, and slag inclusions**, which catalyzed a thin, dense, protective passive layer of crystalline **iron hydrogen phosphate (*misawite*)**. |
""",
    },

    # =========================================================================
    # 11. ENGLISH PROSE & POETRY — LITERARY GLEAM MASTER GUIDE
    # =========================================================================
    {
        "id": "note-eng-lit",
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "title": "English Prose & Poetry Exam Master Guide (Literary Gleam)",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": """# English Prose & Poetry Exam Master Guide (*Literary Gleam*)

## Quick Master Comparison Matrix (All 4 Prescribed Texts)

| Text | Author | Genre | Setting | Central Conflict / Subject | Dominant Literary Device | Core Message / Takeaway |
| --- | --- | --- | --- | --- | --- | --- |
| ***Engine Trouble*** | R. K. Narayan | Humorous Short Story | Malgudi (Gymkhana Grounds) | Winning a useless road engine turns "luck" into financial ruin | **Situational Irony** & gentle social satire | Fate is unpredictable; prized possessions can become comical burdens |
| ***The Gift of the Magi*** | O. Henry | Short Story | Modest New York flat (Christmas Eve) | Young couple sacrifice their greatest treasures for each other | **Situational Irony**, Twist Ending, Biblical Allusion | Selfless love outweighs material value; sacrifice makes givers the wisest Magi |
| ***A Red, Red Rose*** | Robert Burns | Romantic Lyric Ballad | Timeless Scottish pastoral | Expressing eternal love before a temporary parting | **Simile, Hyperbole**, Musical Repetition | True love endures beyond oceans, rocks, time, and physical distance |
| ***The Felling of The Banyan Tree*** | Dilip Chitre | Free-Verse Narrative Poem | Ancestral hilltop in Baroda → Bombay | Father chops down a sacred 200-year-old banyan tree before migrating | **Symbolism**, Imagery, Nature-vs-Urban Contrast | Modernization and displacement sever deep ancestral and ecological roots |

---

## 1. Prose 1: *Engine Trouble* — R. K. Narayan

### Plot Summary (Stage-by-Stage)
1. **The "Lucky" Win:** A traveling showman sets up **"Gaiety Land"** at the Gymkhana Grounds in Malgudi. The narrator buys ticket number **1005** for two annas and wins the grand prize — a **huge, immobilized steam road engine**!
2. **From Pride to Burden:** After the fair leaves, the Municipality charges the narrator **₹10 per month** in ground rent and later serves an eviction notice. Nobody wants to buy it — not even the Municipal Chairman or local contractors.
3. **The Comical Moving Fiasco:** Determined to relocate it to a friend's field, the narrator hires a **temple elephant**, **50 coolies** (at 8 annas each), and **Joseph** (a dismissed bus driver). Instead of steering straight, the engine **zigzags across the road and crashes straight through a compound wall**! The elephant panics, coolies flee, the angry owner demands repairs, and the **narrator is jailed** briefly before paying damages.
4. **The Swamiji Episode:** Desperate, the narrator agrees to let a visiting **Swamiji** run the road engine over his chest as a yogic stunt (hoping the Swamiji's assistant will then drive it away). Seconds before the show, a **police inspector delivers a Magistrate's ban order**, wrecking the plan.
5. **Miraculous Resolution:** Just as the narrator plans to secretly abandon town, a **violent earthquake** strikes Malgudi at night. In the morning, the narrator discovers the road engine has **tumbled neatly into a disused well** — fitting its mouth **"like a cork."** The overjoyed well-owner (who had been ordered by the Municipality to close the hazardous well!) gladly waives all wall damages and takes ownership of the engine!

### Key Themes & Literary Devices
- **Situational Irony:** Winning a "prize" causes misery, debt, and arrest, while a terrifying natural disaster (an earthquake) becomes the narrator's greatest stroke of luck.
- **Gentle Satire of Bureaucracy & Human Foibles:** Pokes mild fun at municipal red tape, self-important Swamijis, and naive optimism without bitterness.
- **Malgudi Realism:** Everyday small-town Indian life rendered with warmth, understated humor, and conversational first-person narration.

### Character Sketches
- **The Narrator ("Talkative Man" archetype):** Ordinary, resourceful, well-meaning, yet perpetually overwhelmed by circumstances; represents the resilient common man caught in absurd luck.
- **Joseph:** Overconfident, dismissed bus driver who claims he can steer anything — directly causes the wall crash.
- **The Swamiji:** Theatrical, boastful mystic whose stunt collapses at the first whiff of legal authority.
- **The Municipal Chairman & Well-Owner:** Pragmatic figures driven strictly by convenience and self-interest.

### Key Glossary Words
- **Gaiety Land:** Name of the traveling carnival/fair.
- **Annas:** Old Indian currency unit (16 annas = 1 rupee).
- **Road Engine:** Heavy steam-powered road-roller used to flatten roads.
- **Disused:** No longer in use; abandoned.
- **Cork:** Stopper sealing a bottle — here, a witty simile for how the engine plugged the well.

---

## 2. Prose 2: *The Gift of the Magi* — O. Henry (William Sydney Porter)

### Plot Summary
1. **Poverty & Devotion:** On Christmas Eve, **Della Dillingham Young** counts her painstakingly saved grocery pennies: **only $1.87** (with 60 cents in pennies). Her husband **Jim's** salary has fallen from $30 to **$20 a week**, and they live in an $8-a-week furnished flat.
2. **Two Priceless Treasures:** The Youngs have only two possessions of great pride — **Jim's ancestral gold pocket watch** (from his father and grandfather) and **Della's cascading knee-length brown hair** (which would make the Queen of Sheba envious, just as Jim's watch would make King Solomon jealous).
3. **Della's Sacrifice:** Determined to buy Jim a gift worthy of his watch, Della rushes to **Madame Sofronie's** shop, sells her gorgeous hair for **$20**, and spends **$21** on a simple, noble **platinum fob chain** (leaving 87 cents). She curls her short hair and prays Jim will still find her pretty.
4. **Jim's Reaction & The Twist:** Jim arrives home at 7 PM and stares at Della in an unreadable trance — not anger, just stunned realization. He hands her his package: a set of **pure tortoiseshell jeweled combs** she had long worshiped in a Broadway shop window. Then Della excitedly shows him the platinum chain — and Jim smiles quietly: **"I sold the watch to get the money to buy your combs."**
5. **The Narrator's Verdict:** O. Henry compares them to the **Magi** (the Three Wise Men who invented the art of giving Christmas gifts). Though both gifts are temporarily unusable, O. Henry declares that among all who give and receive gifts, **Jim and Della are the wisest — *"They are the magi."***

### Key Themes & Literary Devices
- **Selfless Love & Sacrifice:** True love is measured not by price tags or practicality, but by what one willingly gives up for another.
- **Situational Irony & O. Henry Twist Ending:** Each sacrifices the very treasure that makes the other's gift usable — yet the irony deepens rather than diminishes their love.
- **Biblical Allusion:** References to the **Queen of Sheba**, **King Solomon**, and the **Magi** elevate a poor young couple's modest flat into a timeless parable.
- **Symbolism:** Della's **hair** (youth/beauty), Jim's **watch** (family heritage/time), **platinum chain** (quiet nobility), and the **recurring number three** (3 counts of $1.87, 3 characters, 3 Magi).

### Character Sketches
- **Della Dillingham Young:** Impulsive, tender, fiercely devoted, deeply self-sacrificing; briefly anxious about losing her beauty, yet prioritizes Jim's happiness instantly.
- **James "Jim" Dillingham Young:** Quiet, mature, burdened at just 22 by financial responsibility, steady in affection — handles the ironic twist with grace and gentle humor.
- **Madame Sofronie:** Crisp, businesslike, unsentimental hair-goods dealer who contrasts sharply with Della's emotional warmth.

### Key Glossary Words
- **Parsimony:** Extreme unwillingness to spend money; thriftiness.
- **Imputation:** An accusation or suggestion (here, of being miserly).
- **Depreciate:** Diminish in value.
- **Fob Chain:** Short chain attached to a pocket watch.
- **Magi:** The three wise men from the East who brought gifts to the infant Jesus.
- **Chronicle:** A factual written record or narrative.

---

## 3. Poetry 1: *A Red, Red Rose* — Robert Burns (1794)

### Stanza-by-Stanza Analysis
- **Stanza 1 (*Visual & Auditory Beauty*):** *"O my Luve is like a red, red rose / That's newly sprung in June; / O my Luve is like the melodie / That's sweetly played in tune."*
  - Compares his beloved (and his love) to a freshly bloomed June rose (vibrant, alive, fragrant) and a perfectly tuned sweet melody (harmonious, emotionally moving).
- **Stanza 2 (*Depth & Permanence*):** *"So fair art thou, my bonnie lass, / So deep in luve am I; / And I will luve thee still, my dear, / Till a' the seas gang dry."*
  - Links the intensity of his devotion to her beauty, swearing to love her until every ocean evaporates.
- **Stanza 3 (*Cosmic Hyperbole*):** *"Till a' the seas gang dry, my dear, / And the rocks melt wi' the sun; / I will love thee still, my dear, / While the sands o' life shall run."*
  - Escalates vows to cosmic impossibilities (seas drying, solid rocks melting) and affirms love for the entire duration of mortal life (hourglass metaphor).
- **Stanza 4 (*Tender Farewell & Promise of Return*):** *"And fare thee weel, my only luve! / And fare thee weel awhile! / And I will come again, my luve, / Though it were ten thousand mile."*
  - Reveals the occasion: a **temporary parting**. Ends on absolute reassurance that no distance ("ten thousand mile") can keep him from returning.

### Form, Rhyme & Poetic Devices (Exam Must-Cites)
- **Form & Meter:** Traditional 4-stanza **Scottish Ballad** (quatrains in alternating iambic tetrameter & trimeter) with musical **`ABCB`** rhyme scheme (Stanza 1 also echoes `ABAB` slant).
- **Simile:** *"like a red, red rose"*, *"like the melodie"*.
- **Hyperbole (Exaggeration):** *"Till a' the seas gang dry"*, *"the rocks melt wi' the sun"*, *"ten thousand mile"*.
- **Metaphor:** *"the sands o' life shall run"* (human lifespan compared to sand flowing through an hourglass).
- **Repetition / Epizeuxis:** *"red, red"*, *"my dear"*, *"my luve"*, *"fare thee weel"* — builds song-like rhythm and emotional urgency.
- **Imagery:** Visual (*red rose in June, melting rocks*), Auditory (*melodie sweetly played in tune*).

### Scots-to-English Glossary
| Scots Word | Meaning | Scots Word | Meaning |
| --- | --- | --- | --- |
| **Luve** | Love / Beloved | **Gang** | Go |
| **Art thou** | Are you | **Wi'** | With |
| **Bonnie** | Pretty / Beautiful | **O'** | Of |
| **Lass** | Young woman / Girl | **Fare thee weel** | Farewell / Goodbye |
| **A'** | All | **Melodie** | Melody / Tune |

---

## 4. Poetry 2: *The Felling of The Banyan Tree* — Dilip Chitre

### Structured Summary & Progression
1. **The Father's Command:** The poet's father orders all tenants out of the houses surrounding their ancestral home on a hilltop in **Baroda** and has the structures demolished one by one — leaving only the family house and the ancient trees.
2. **Sacred Tradition vs Pragmatic Authority:** The poet's **grandmother** protests that **trees are sacred** and felling them is a crime. Ignoring her, the father orders the **sheoga, oudumber, and neem** trees cut down, and finally targets the **huge, 200-year-old Banyan tree** (three times taller than their house, with a **50-foot trunk circumference** and **scraggy aerial roots plunging 30 feet** into the earth).
3. **The Seven-Day "Slaughter":** First, the high branches are sawed off, causing **insects and birds to flee** their destroyed habitat. Then **fifty men with axes** chop rhythmically at the giant trunk for **seven full days**. When it crashes down, its cross-section reveals **two hundred annual rings** — two centuries of living history. The young poet watches with a mix of **"fascination and terror."**
4. **Uprooting & Modern Alienation:** Soon after, the family migrates from **Baroda to Bombay (Mumbai)** — a concrete city where **"there are no trees except the one / Which grows and seethes in one's dreams, its aerial roots / Looking for ground to strike."**

### Core Themes
- **Uprooting & Cultural Displacement:** Felling the 200-year-old banyan literally and metaphorically severs the family's ancestral roots before urban migration.
- **Ecological Grief & Modernization:** Highlights the violence inflicted on living ecosystems (homeless birds/insects) in the name of urban progress.
- **Clash of Worldviews:** Grandmother's reverent ecological spirituality vs the father's patriarchal, utilitarian authority.
- **Haunting Memory:** The tree refuses to die psychologically — it survives inside the poet's subconscious, its aerial roots still searching for earth in concrete Bombay.

### Poetic Devices & Imagery
- **Central Symbolism:** The **Banyan Tree** symbolizes ancestral continuity, ecological sanctuary, and rooted identity; its **aerial roots** symbolize the displaced migrant's yearning to belong.
- **Diction & Emotional Contrast:** Harsh violent words (**"massacred" / "slaughter" / "raw mythology"**) evoke mourning, contrasting with the grandmother's sacred reverence.
- **Sensory Imagery:** *"scraggy aerial roots"*, *"fifty men with axes chopped and chopped"*, *"two hundred rings"*, *"seethes in one's dreams."*
- **Form:** Autobiographical **free verse** (unrhymed, conversational narrative cadence) mirroring raw personal memory.

### Key Glossary Words
- **Felling:** Cutting down a tree.
- **Sheoga / Oudumber / Neem:** Traditional Indian trees (drumstick, cluster fig, neem) deeply embedded in domestic and sacred ecology.
- **Scraggy:** Rough, thin, uneven, and tangled.
- **Circumference:** Distance around the circular trunk (50 feet — emphasizing massive age).
- **Slaughter:** Violent killing (personifies the felling of the tree as an act of violence).
- **Seethes:** Boils or churns with restless, suppressed energy (how the lost tree lives on in the poet's dreams).

---

## 5. High-Scoring Exam Answer Blueprint (Long & Short Answers)
1. **Opening Hook (2 lines):** Name the **exact title**, **author**, and **central theme/device** right in sentence 1.
2. **Structured Middle (3–4 bullet/paragraph points):** Trace key plot/stanza moments using **2–3 exact textual details** (e.g., *ticket 1005, ₹10 rent, $1.87, Mme Sofronie, "sands o' life", 50 men / 7 days / 200 rings*).
3. **Concluding Synthesis (2 lines):** Tie back directly to the question's keyword (irony / sacrifice / permanence / uprooting).
""",
    },
]
