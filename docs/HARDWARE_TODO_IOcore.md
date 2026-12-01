# IO-Core hardware: action list

Date: 2026-11-27 · Source: `hardware/IO-Core` (now `IO-Core-Basic` / `IO-Core-Power`; schematic and PCB of 27-11, ~23:25), netlist via `kicad-cli`,
parts looked up at LCSC. Goal: make the IO-Core usable as an NX-Master too, with a passive
connector board (64 buttons) on the TTL headers.

Legend: **Must** = broken or out of spec, **Advice** = sensible, **Option** = if you feel like it.

## Status 2026-11-30 (routed board)

Checked against the schematic netlist (30-11, 21:31; items 1, 2, 7b and 11 again at 22:02) and the PCB (DRC with schematic parity via `kicad-cli`).

| # | What | Status |
|---|---|---|
| 13 | OUT terminals are inverted | **Open (Must)**: pin HIGH → NPN on → gate low → MOSFET **off**; pin LOW → MOSFET **on**. The firmware drives an output that is *on* HIGH, so with today's firmware every OUT conducts while its output is *off* (pulse outputs keep a coil energised). Decision pending: invert these outputs in the firmware for the IOcore board, or make the stage non-inverting on the next board (pin → resistor → gate, with a pull-down). |
| 14 | A6 / A7 pull-ups R2105 / R2106 | **Check**: they became 47k together with the base resistors (30-11, 22:02). They were 10k. 47k makes resistor-ladder values sit close together and changes what the NX matrix reads. Probably 10k was meant. |
| 1 | EEPROM | U801 24LC256 on +5V, A0–A2/WP to GND, C801 100 nF, JP201/JP202 open by default, R205/R206 4k7 pull-up to +5V on the EEPROM side: **done**. |
| 2 | Base resistor 47k | All 16 ports (R2203, R603 … R2303) 47k, C25819: **done** (22:02). R2401 (BT-STATE) stays 10k. |
| 3 | Bulk electrolytic VCC | C1102 470 µF 35 V (C3350): **done**. It sits at the POW input (189, 85), not at the output terminals at the bottom. That works; shorter is better (Advice). TVS/PTC: no (Advice/Option). |
| 4 | 22 µF | C901 + C908 2 × 10 µF 50 V 1206, C904/C905 on 0805, C907 470 µF 10 V: **done**. |
| 5a | Inductor | L901 APH1040 (C5349715): **done**. |
| 5b | Bootstrap | Open: C902 (100 nF) is still next to C903 (22 nF) and gets fitted (Advice: DNP). |
| 5c–5e | Vin margin, short-proof 5V, gate pull-ups | Open (Advice): still MT2499A, no SY6280, gate pull-ups on +5V. |
| 6a | USB back-feed | D1201 (SS54) from VBUS to +5V: **done**. |
| 6b | LDO dissipation | Open: still 78L05, and the gate pull-ups still hang on +5V (see 5e). Measure the temperature on the first board. |
| 7a | DCC resistor | R302 + R303, 2 × 680 Ω 0805 in series: **done**. ~0.1 W per resistor at 18 V track voltage; safe up to ~19 V. |
| 7b | 6N137 decoupling | C304 100 nF 0402 from +5V to GND, 7 mm from the centre of U1001: **done**. |
| 7c | DCC LED | LED and resistor are gone from `/DCC`: **solved**. |
| 8a | Link RX | R705 4k7, R3101 470 Ω: **done**. |
| 8b | Bluetooth | J2102 pin 4 = RX, pin 5 = TX (fits the ZS-040): **done**. A fitted module drives RX directly, and then the link input does not work. That is intended: bluetooth is for configuring, and then you are not playing. |
| 8c | DFPlayer RX | R2501 1k in series: **done**. |
| 9 | ATmega decoupling | Open (Advice): still a single 100 nF (C202) for VCC and AVCC, AREF unconnected. |
| 10 | USB-C | Not done (Option). |
| 11 | Layout | (30-11, 22:02) DRC **0 violations**, **0 unconnected**, schematic parity **0**. |

## Overview

| # | What | Weight |
|---|---|---|
| 1 | Add an I2C EEPROM, with solder jumpers on SDA/SCL | Must (for NX) |
| 2 | Base resistor of all 16 port NPNs 10k → 47k | Advice |
| 3 | Bulk electrolytic on VCC (coil kickback) | Must |
| 4 | Wrong 22 µF (0805 on 0603 pads, 25 V on VCC) | Must |
| 5 | Buck: inductor, Vin margin, short-proof 5V outputs | Must / Advice |
| 6 | LDO: too much dissipation, USB feeds back | Must |
| 7 | DCC input: R301 too hot (0805 → 1206), decoupling, LED pulls the level down | Must |
| 8 | Link/serial: opto does not pull RX low, BT TX/RX, DFPlayer resistor | Must / Check |
| 9 | ATmega decoupling (VCC, AVCC, AREF) | Advice |
| 10 | USB-C instead of Mini-B | Option |
| 11 | Layout | Must / Advice |
| 12 | What is already good | — |
| 13 | OUT terminals are inverted against the firmware | Must |
| 14 | A6 / A7 pull-ups became 47k | Check |

---

## 1. I2C EEPROM for NX (Must)

The NX firmware stores the routes in an external 24LC256 (32 KB). There is none on the board yet.

- **IC**: AT24C256C-SSHL-T, SOIC-8, LCSC **C6482**. This is the same as the 24LC256.
- **Connection**:
  - VCC = **+5V**, the ATmega rail (not +5VA). Then it also works on USB alone, when you upload routes.
  - GND, A0/A1/A2 = GND (address 0x50), WP = GND (writing allowed).
  - **100 nF** directly between pin 8 and pin 4.
- **SDA** = PC4 / A4 = net `/P15`; **SCL** = PC5 / A5 = net `/P16`.
- **Solder jumpers: yes, two of them** (SDA and SCL), between the port net and the EEPROM. **Open by default.**
  - Why: on a normal IO-Core, P15/P16 are ordinary ports. If they switch while the EEPROM is
    connected, the EEPROM sees random "I2C" edges.
  - An NX board gets two blobs of solder.
  - Use a 2-pad jumper (`Jumper:SolderJumper_2_Open`).
- **Pull-ups: 2 × 4k7 to +5V on the EEPROM side of the jumpers.**
  - The port pull-ups R2101 (P15) and R2301 (P16), 4k7, sit on the ATmega side. Because of the 10k to the
    NPN base, the bus only idles at **~3.6 V** with them. The 24C256 and the ATmega TWI both want
    ≥ 0.7 × VCC = **3.5 V**.
  - With the jumpers closed, the extra 4k7s are in parallel: 2k35 together. Idle ≈ 0.65 + 4.35 × 10/12.35 ≈
    **4.2 V**; with item 2 (47k) ≈ 4.7 V. Pulling low costs 2.1 mA, within the I2C limit of 3 mA.
  - With the jumpers open, they keep the EEPROM pins neatly high, and the ports of a normal IO-Core
    do not notice anything.
  - R2101/R2301 stay 4k7. The NX change then sits entirely behind the jumpers.
- On an NX board, nothing should be connected to the screw terminals of P15/P16. The MOSFETs then switch along
  with the I2C clock.

## 2. Ports P1–P16: base resistor 10k → 47k (Advice)

Every port pin has 4k7 to +5V, 220 Ω to the TTL header and **10k to the base of the NPN**
(R2203 at P1, R2103 at P15, and so on). That 10k plus the Vbe pulls the pin at idle to
0.65 + 4.35 × 10/14.7 ≈ **3.6 V**.

- With **47k**: idle ≈ 0.65 + 4.35 × 47/51.7 ≈ **4.6 V**.
- The NPN still saturates easily: Ib ≈ 90 µA, and the collector only has to sink 0.5 mA (R?204 10k).
- This gives more margin for:
  - the NX matrix: "high" ≥ 3.0 V, pressed ≈ 1.1 V;
  - the I2C bus (item 1);
  - anything that uses a TTL header as an input.
- Change all 16 at once, same footprint.
- Part: **C25819**, UNI-ROYAL 0603WAF4702T5E, 47k 1 % 0603. A **Basic** part at JLCPCB, with
  ~4.46 million in stock (30-11-2026).

## 3. Bulk electrolytic on VCC (Must)

VCC (after the bridge) now only has ceramics: C901 22 µF, C301 470 nF and C1101 100 nF.

- The SM4007s on each port put the kickback of a coil **back onto VCC**. The bridge lets no current
  flow back to the supply, so that energy goes into the capacitors.
- Example: a 10 mH coil drawing 2 A holds 20 mJ.
  - Into 22 µF: VCC goes from 17 V to **~46 V**. That kills the buck (21 V) and the AO3400 (30 V).
  - Into 470 µF: to **~19 V**.
- **Do**: an electrolytic of **470 µF 35 V** (or 2 × 220 µF) on VCC, **at the output terminals bottom right**.
  That is where the current comes from and where it goes.
- **Advice**: a TVS after the bridge (for example SMBJ24A) as a safety net. That only works once the buck can
  handle more than 21 V (item 5c); otherwise the TVS clamps too high to save the buck.
- **Option**: a PTC or fuse in the POW input (for example 3 A). It protects against a
  shorted MOSFET or a wiring fault.

## 4. The 22 µF capacitors C901, C904, C905 (Must)

- Part C45783 = **CL21A226MAQNNNE**. That is an **0805**, but the footprint is `C_0603`.
  JLC places an 0805 on 0603 pads.
- **C901 is on VCC**: 25 V at 17–22 V. That is too tight. On top of that, DC bias leaves only a
  few µF.
  - Replace with **2 × 10 µF 50 V (1206)**, or 22 µF 35 V 1206.
- **C904/C905 (+5VA)**: change the footprint to 0805, or pick a 22 µF 0603 rated 10 V.
- **C907** (470 µF electrolytic on +5VA) is **6.3 V**. That works, but 10 V is better.

### New parts for the buck (LCSC, 28-11-2026)

| Ref | Becomes | LCSC | Footprint (KiCad) | Stock / price |
|---|---|---|---|---|
| C901 (VCC) | 2 × 10 µF 50 V X5R, Samsung CL31A106KBHNNNE | **C13585** | `Capacitor_SMD:C_1206_3216Metric` | 117k / ~$0.03 |
| C904, C905 (+5VA) | 22 µF 25 V, the current part stays | **C45783** | → `C_0805_2012Metric` (was 0603) | 346k |
| C907 (+5VA) | 470 µF **10 V** electrolytic, KNSCHA RST470UF10V029 | **C4747954** | `CP_Elec_6.3x7.7` (stays) | 166k / ~$0.03 |
| L901 | 10 µH molded, **7.8 A / Isat 8.5 A**, 30 mΩ, APV APH1040T100M | **C5349715** | `Inductor_SMD:L_APV_APH1040` | 12k / ~$0.19 |
| L901 (alternative) | same, Changjiang FXL1040-100-M | **C475915** | `Inductor_SMD:L_Changjiang_FXL1040` | 61k / ~$0.29 |
| new, VCC bulk (item 3) | 470 µF 35 V electrolytic, Honor RVT1V471M1010 | **C3350** | `CP_Elec_10x10` | 92k / ~$0.11 |

- A **molded** inductor (1040) saturates gradually. That is exactly what you want for hiccup after a short circuit.
  It is ~11 × 10 mm though, so 3 mm larger than now.
- An 8 × 8 inductor is not an option. The current limit of the MT2499A is **5.8 A** (datasheet), and no
  8040 at LCSC reaches that: the best one (CKNR8040Z) has an Isat of 5 A, the common ones 3.6–4.1 A.
- The Bourns SRN8040-100M, which the current footprint is for, has an Isat of 3.4 A and only 3 of them
  are in stock.

## 5. Buck +5VA (MT2499A) and making it short-proof

What is already good:

- Feedback: 0.925 V × (1 + (220k ∥ 150k)/20k) = **5.05 V**. That is correct.
- According to the datasheet (Rev1.0):
  - **cycle-by-cycle current limit** at 5.8 A (high-side switch);
  - **hiccup**: if FB drops below 70 % of 0.925 V, the IC restarts periodically. This is explicitly meant
    for a dead short to GND;
  - thermal shutdown at 175 °C, soft-start of 1 ms, UVLO 4.2 V.

  So the IC survives a short circuit on +5VA.
- The datasheet gives R1 as 88.7k (recommended ~100k) with R2 20k. Your 220k ∥ 150k = 89.2k does exactly
  that.
- EN may be tied to VIN: the abs max of both is 23 V.
- Very good design: the ATmega, CH340 and 6N137 hang on the **separate LDO rail +5V**. A short circuit
  on +5VA therefore leaves the logic alive.

What needs to be better:

**5a. Inductor L901 (Must).**
- CY75-10UH (C2929438): **2.31 A**, Isat not specified, 7.8 × 7 mm.
- The current limit is 5.8 A. On overload or a short circuit this inductor saturates well before the
  IC steps in.
- Use a 10 µH with **Isat > 5.8 A**: the molded APH1040 or FXL1040 from the table (Isat 8.5 A).
  The datasheet asks for 4.7–22 µH, with a DC current of at least 1.25 × the maximum load.

**5b. Bootstrap (Advice).**
- C902 (100 nF) and C903 (22 nF) are **both** between BS and SW.
- The datasheet uses **22 nF** (C2 in figure 1). Keep C903 (22 nF) and set C902 to DNP (do not fit).
  Leave the pads as a spare.

**5c. Vin margin (Advice).**
- The MT2499A works from 4.5 to **21 V**; the abs max is 23 V. The datasheet also mentions an **OVP of 22 V**
  (typical): above that it stops switching.
- With an 18 V supply plus spikes that is little margin, and then you also cannot fit a sensible TVS.
- Consider a buck with Vin up to 28–36 V (for example TPS54202, 4.5–28 V, 2 A, hiccup). That is a
  candidate, not yet checked for JLC stock and pinout.
- If you keep 21 V: put "max. 16 V AC or 18 V DC" in the manual.

**5d. Short-proof 5V outputs (Advice, this is the real "short circuit proof").**
- The 5V pins on the headers (+5VA) go to the outside world: servos, sensors, dupont cables. That is
  where things go wrong.
- Put a **current-limiting high-side switch** in between: **SY6280AAC**, LCSC **C55136** (SOT-23-5,
  2.4–5.5 V, 2 A, overcurrent, short circuit, overtemperature, reverse blocking, ~120k in stock).
- Layout:
  - **SW1**: 5V of the left headers (J2803, J2804).
  - **SW2**: 5V of the right headers (J3003, J3004) and J2902 (extra 5V).
  - **Not switched**: DFPlayer, bluetooth, link output J3007, LED D203.
- A short circuit on a header then only switches off that bank. The link to the other boards,
  the DFPlayer and the buck keep working. The board recovers by itself once the short is gone.
- You set the current limit with a resistor on ISET. Set it to ~1.5 A per bank.
  **Take the formula from the datasheet**; I believe I ≈ 6800 / RSET, but you must check that.
- EN to +5VA. 1 µF in, 10 µF out.
- Cheaper alternative: a PTC per bank (1206, ~1.1 A hold). It is slower and only recovers after
  cooling down.

**5d2. PowerPAD footprint (Advice).**
- The datasheet recommends a land of **3.51 × 2.62 mm** for the exposed pad. In the KiCad footprint
  `TI_SO-PowerPAD-8` it is only 3.10 × 2.41 mm, smaller than the pad itself (3.15–3.45 × 2.26–2.56).
- Make your own copy with a 3.5 × 2.6 pad and put 4–6 vias in it (0.3 mm drill) to a solid
  GND plane on the bottom. θJA is 50 °C/W, and you only get that with this copper.
- The datasheet also asks for:
  - the Cin–VIN–GND loop as small as possible;
  - FB short, and far away from SW and VOUT;
  - large copper areas on IN, SW and especially GND for cooling.

**5e. Gate pull-ups to +5VA (Advice, see also item 6).**
- The 16 gate pull-ups (R?204, 10k) now hang on +5V (LDO).
- On +5VA it saves ~8 mA in the LDO. If +5VA drops out, all MOSFETs go **off**: safe.

## 6. LDO +5V and USB (Must)

**6a. USB feeds back.**
- VBUS of J702 is connected **directly** to +5V, which is also the output of the 78L05.
  - With USB only: 5 V is on the LDO output without input voltage, so reverse current
    flows through the 78L05.
  - With both connected: the LDO pushes current into the PC.
- **Do**: a Schottky from VBUS to +5V: B5819W (C8598, SOD-123) or SS14 (C2480, SMA).
- On USB only, the ATmega then gets ~4.6 V. That is fine for 16 MHz.

**6b. Dissipation of the 78L05.**
- Load on +5V: ATmega ~10 mA, CH340 ~12 mA, 6N137 ~10 mA, 16 gate pull-ups ~8 mA, and per active
  port ~1 mA (4k7) → **40–55 mA**.
- At VCC = 17 V that is (17 − 5) × 0.05 ≈ **0.6 W** in a SOT-89. That runs into its thermal
  limit.
- **Do**:
  - Gate pull-ups to +5VA (5e).
  - A large copper area (≥ 2 cm², with vias to GND) on the tab.
  - Measure the temperature on the first board.
- **Option**: 100 Ω in series in front of the LDO input. It takes over part of the heat.

## 7. DCC input (6N137) (Must)

Assumption: J301 receives the track signal (±12–22 V).

**7a. R301 (1k5, 0805) gets too hot above ~14 V.**
- Circuit: J301 pin 1 → R301 → 6N137 pin 2 (LED anode), pin 3 → J301 pin 2. D1001 (1N4148WS)
  sits anti-parallel across the LED.
- So current flows through R301 in **both** half cycles: through the LED and through D1001. Power
  ≈ (V − 1)² / R.
- The 6N137 needs at least ~5 mA, recommended 6.3–15 mA. At 12 V on the track,
  **1k5 is the maximum** (≈ 7 mA).
- 0805 (0.125 W, ~680 K/W to the hottest spot), at 25 °C ambient:

| Track voltage | Power | Hottest spot | Verdict |
|---|---|---|---|
| 14 V | 0.11 W | ≈ 100 °C | within spec |
| 16 V | 0.15 W | ≈ 127 °C | 20 % over spec |
| 18 V | 0.19 W | ≈ 154 °C | at the maximum |
| 22 V | 0.29 W | > 200 °C | broken |

- **Do**: R301 → **1k5 in 1206** (0.25 W). Safe up to ~19 V track voltage, no extra cost.
- Also G scale (22 V): **2 × 750 Ω in 1206, in series**. 0.14 W per resistor, and more creepage distance.
- Check the threshold current (IFT/IFH) in the datasheet of C110020.

**7b. Decoupling.**
- The 6N137 has no capacitor of its own; the datasheet requires one.
- **Do**: 100 nF directly on pin 8–5 of U1001.

**7c. The DCC LED pulls the signal down.**
- D204 with R206 (3k3) hangs from DCC_TTL to GND, and the pull-up is R1003 (10k).
- "High" then becomes 1.9 + 3.3k × 0.23 mA ≈ **2.7 V**, while the ATmega wants ≥ 3.0 V. D2 then reads
  out of spec.
- **Do**: turn the LED around, **from +5V via 3k3 to DCC_TTL**. It then lights when low and does not load the
  high level. Same amount of light, because DCC is symmetric.
- Or: R1003 → 1k.

## 8. Link, serial, bluetooth, DFPlayer

**8a. Link input (EL814) does not pull RX low (Must).**
- RX (PD0) is held high at idle by the **CH340 TXD via R705 (1k)**. The CH340 hangs on +5V,
  so it is always on.
- To get RX below 1.5 V, the EL814 has to sink **3.5 mA**.
- The LED current of the link is (5 − 1.2) / (1k + 220) ≈ 3.1 mA. With a CTR of min 20 % that is **0.6 mA**.
  If it works on the bench, that is luck.
- **Do**:
  - R705 → **4k7**: then 0.75 mA is needed, and programming via USB at 115200 still works.
  - R3101 → **470 Ω**: IF ≈ 5.5 mA, so at least 1.1 mA out of the opto.
  - On the link (9600 baud) the EL814 is fast enough.

**8b. Bluetooth TX/RX (Check).**
- J2102 pin 4 = ATmega **TX**, pin 5 = ATmega **RX**.
- The common HC-05 boards (ZS-040) have the order EN–VCC–GND–**TXD–RXD**–STATE. Then
  module TXD sits on ATmega TX.
- Check this with your module; pins 4 and 5 probably need to be swapped.

**8c. DFPlayer RX (Advice).**
- U1301 pin 2 (RX) is connected directly to the ATmega TX, but the DFPlayer is 3.3 V. The makers recommend
  **1k in series**.
- This also prevents the well-known hum in the speaker.

**8d. Net names (Option).**
- The main UART is called `/DFPlayer/Rx` and `/DFPlayer/Tx`. Rename them to `RXD`/`TXD`; that reads better.

## 9. ATmega decoupling (Advice)

- There is now one 100 nF (C202) for VCC (pin 4 and 6) and AVCC (pin 18) together. AREF (pin 20) is not
  connected to anything.
- **Do**: 100 nF per VCC pin, 100 nF on AVCC, and **100 nF from AREF to GND**. That last one makes
  analogRead on A6/A7 (ladder, NX matrix) quieter.

## 10. USB-C (Option)

- Connector: **HRO TYPE-C-31-M-12**, LCSC **C165948**. The footprint is standard in KiCad 8:
  `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12`. It costs ~$0.17 and there are ~377k in stock.
- **CC1 and CC2 each get their own 5.1k to GND** (C23186). Not shared, otherwise a
  C-to-C charger does not deliver 5 V.
- A6+B6 = D+, A7+B7 = D−, to the CH340.
- VBUS via the Schottky from 6a. Shield to GND.

## 11. Layout

- **Must**:
  - Still outside the board: **J2501** (audio terminal), **D202/D203** and **R203/R204** (LEDs).
  - The **DFPlayer** overlaps the mounting hole top right and R3001/R3101.
  - DRC clearance:
    - track XO at 0.03 mm from pad 1 of Y701;
    - GND via at 0.12 mm from pad 1 of Y201.
- **Power (Advice)**:
  - The input is top left and VCC is needed bottom right. The main problem is the **GND return** of
    the coils running under the ATmega.
  - Best solution: the power block (POW+DCC 4-pole, bridge, buck, LDO, 6N137) **top right**, and
    VCC down along the right edge. The DFPlayer and the audio terminal then move to the left.
  - Alternative: VCC ≥ 2 mm along the edge, the MOSFET sources with their own wide GND back to the bridge,
    and the logic GND at a single point (star point).
  - A 2 mm VCC track on 1 oz can handle ~3 A continuous.
- **Terminals (Advice)**:
  - All at the same y (now 71.0 versus 69.47).
  - POW+DCC and prev+next each as one 4-pole terminal.
  - Let them stick out over the edge by the same amount.
- **LDO**: a copper area on the tab (6b).
- **Electrolytic VCC**: at the terminals bottom right (3).

## 13. OUT terminals are inverted (Must)

- Pin HIGH → NPN on → gate low → MOSFET **off**. Pin LOW → MOSFET **on**.
- The firmware drives an output that is *on* HIGH. So with today's firmware, every OUT conducts while its
  output is *off*. Pulse outputs keep a coil energised.
- Decision pending:
  - invert these outputs in the firmware for the IOcore board, or
  - make the stage non-inverting on the next board: pin → resistor → gate, with a pull-down.

## 14. A6 / A7 pull-ups R2105 / R2106 (Check)

- They became 47k together with the base resistors (30-11, 22:02). They were 10k.
- 47k makes resistor-ladder values sit close together and changes what the NX matrix reads.
- Probably 10k was meant.

## 12. What is already good

- The full bridge with SS54s: the polarity of POW does not matter.
- A separate logic rail (LDO) and peripheral rail (buck).
- Outputs are **off at reset**: the pin is an input, the 4k7 pulls high, the NPN conducts and the gate is low.
  (Only until the firmware drives the pin: see item 13.)
- A flyback diode (SM4007) per output.
- An anti-parallel diode across the LED of the 6N137.
- Auto-reset via DTR (CH340) and via bluetooth STATE.
- A6/A7 have their own pull-up (R2105/R2106, meant as 10k: see item 14). This makes the NX connector board
  resistor-free.
- NeoPixel (NX): D13 is on ICSP pin 3 and +5V on pin 2. Do power the pixels from +5VA, not from the
  78L05.
