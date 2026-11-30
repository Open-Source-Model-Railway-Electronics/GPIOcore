# IO-Core hardware: actielijst

Datum: 2026-11-27 · Bron: `hardware/IO-Core` (schema en PCB van 27-11, ~23:25), netlist via `kicad-cli`,
onderdelen opgezocht bij LCSC. Doel: de IO-Core ook als NX-Master kunnen gebruiken, met een passief
connector board (64 knoppen) op de TTL-headers.

Legenda: **Moet** = stuk of buiten spec, **Advies** = verstandig, **Optie** = als je zin hebt.

## Stand 2026-11-30 (gerouteerd board)

Nagelopen op de netlist van het schema (30-11, 21:31; punt 1, 7b en 11 opnieuw om 21:52) en de PCB (DRC met schema-pariteit via `kicad-cli`).

| # | Wat | Stand |
|---|---|---|
| 1 | EEPROM | U801 24LC256 op +5V, A0–A2/WP aan GND, C801 100 nF, JP201/JP202 standaard open, R205/R206 4k7 pull-up naar +5V aan de EEPROM-kant: **klaar**. |
| 2 | Basisweerstand 47k | Open: alle 17 nog 10k (Advies). |
| 3 | Bulk-elco VCC | C1102 470 µF 35 V (C3350): **klaar**. Hij zit bij de POW-ingang (189, 85), niet bij de uitgangsklemmen onderaan. Dat werkt; korter is beter (Advies). TVS/PTC: niet (Advies/Optie). |
| 4 | 22 µF | C901 + C908 2 × 10 µF 50 V 1206, C904/C905 op 0805, C907 470 µF 10 V: **klaar**. |
| 5a | Spoel | L901 APH1040 (C5349715): **klaar**. |
| 5b | Bootstrap | Open: C902 (100 nF) staat nog naast C903 (22 nF) en wordt bestukt (Advies: DNP). |
| 5c–5e | Vin-marge, kortsluitvaste 5V, gate-pull-ups | Open (Advies): nog MT2499A, geen SY6280, gate-pull-ups op +5V. |
| 6a | USB terugvoeding | D1201 (SS54) van VBUS naar +5V: **klaar**. |
| 6b | LDO-dissipatie | Open: nog 78L05, en de gate-pull-ups hangen nog op +5V (zie 5e). Meet de temperatuur op het eerste board. |
| 7a | DCC-weerstand | R302 + R303, 2 × 680 Ω 0805 in serie: **klaar**. ~0,1 W per weerstand bij 18 V railspanning; tot ~19 V veilig. |
| 7b | 6N137-ontkoppeling | 100 nF 0402 op pin 8–5 van U1001 staat in het schema (blad DCC). **Nog doen**: annoteren (heet nog `C?`), dan Update PCB en plaatsen bij U1001. |
| 7c | DCC-LED | LED en weerstand zijn weg van `/DCC`: **opgelost**. |
| 8a | Link-RX | R705 4k7, R3101 470 Ω: **klaar**. |
| 8b | Bluetooth | J2102 pin 4 = RX, pin 5 = TX (past op ZS-040): **klaar**. Een geplaatste module drijft RX direct, en dan werkt de link-ingang niet. Dat is zo bedoeld: bluetooth is voor het configureren, en dan speel je niet. |
| 8c | DFPlayer RX | R2501 1k in serie: **klaar**. |
| 9 | ATmega-ontkoppeling | Open (Advies): nog één 100 nF (C202) voor VCC en AVCC, AREF los. |
| 10 | USB-C | Niet gedaan (Optie). |
| 11 | Layout | (30-11, 21:52) DRC **0 overtredingen**, **0 onverbonden**; de GND-via's zitten erin. Schema-pariteit: alleen de footprint van de nieuwe `C?` (7b) ontbreekt nog. |

## Overzicht

| # | Wat | Gewicht |
|---|---|---|
| 1 | I2C-EEPROM erbij, met soldeerjumpers op SDA/SCL | Moet (voor NX) |
| 2 | Basisweerstand van alle 16 poort-NPN's 10k → 47k | Advies |
| 3 | Bulk-elco op VCC (terugslag van spoelen) | Moet |
| 4 | Verkeerde 22 µF (0805 op 0603-pads, 25 V op VCC) | Moet |
| 5 | Buck: spoel, Vin-marge, kortsluitvaste 5V-uitgangen | Moet / Advies |
| 6 | LDO: te veel dissipatie, USB voedt terug | Moet |
| 7 | DCC-ingang: R301 te heet (0805 → 1206), ontkoppeling, LED drukt het niveau omlaag | Moet |
| 8 | Link/serieel: opto haalt RX niet laag, BT TX/RX, DFPlayer-weerstand | Moet / Check |
| 9 | ATmega-ontkoppeling (VCC, AVCC, AREF) | Advies |
| 10 | USB-C in plaats van Mini-B | Optie |
| 11 | Layout | (30-11, 21:52) DRC **0 overtredingen**, **0 onverbonden**; de GND-via's zitten erin. Schema-pariteit: alleen de footprint van de nieuwe `C?` (7b) ontbreekt nog. |
| 12 | Wat al goed is | — |

---

## 1. I2C-EEPROM voor NX (Moet)

De NX-firmware slaat de routes op in een externe 24LC256 (32 KB). Die zit nu nergens.

- **IC**: AT24C256C-SSHL-T, SOIC-8, LCSC **C6482**. Dat is hetzelfde als de 24LC256.
- **Aansluiting**:
  - VCC = **+5V**, de ATmega-rail (niet +5VA). Dan werkt hij ook met alleen USB, als je routes uploadt.
  - GND, A0/A1/A2 = GND (adres 0x50), WP = GND (schrijven mag).
  - **100 nF** direct tussen pin 8 en pin 4.
- **SDA** = PC4 / A4 = net `/P15`; **SCL** = PC5 / A5 = net `/P16`.
- **Soldeerjumpers: ja, twee stuks** (SDA en SCL), tussen het poortnet en de EEPROM. **Standaard open.**
  - Waarom: P15/P16 zijn op een gewone IO-Core normale poorten. Als die schakelen terwijl de EEPROM eraan
    hangt, ziet de EEPROM willekeurige "I2C"-flanken.
  - Een NX-board krijgt twee klodders tin.
  - Gebruik een 2-pads jumper (`Jumper:SolderJumper_2_Open`).
- **Pull-ups: 2 × 4k7 naar +5V aan de EEPROM-kant van de jumpers.**
  - De poort-pull-ups R2101 (P15) en R2301 (P16), 4k7, zitten aan de ATmega-kant. Door de 10k naar de
    NPN-basis staat de bus daarmee in rust op maar **~3,6 V**. De 24C256 en de ATmega-TWI willen allebei
    ≥ 0,7 × VCC = **3,5 V**.
  - Met de jumpers dicht staan de extra 4k7 parallel: samen 2k35. Rust ≈ 0,65 + 4,35 × 10/12,35 ≈
    **4,2 V**; met punt 2 (47k) ≈ 4,7 V. Laag trekken kost 2,1 mA, binnen de I2C-norm van 3 mA.
  - Met de jumpers open houden ze de EEPROM-pinnen netjes hoog, en de poorten van een gewone IO-Core
    merken er niets van.
  - R2101/R2301 blijven 4k7. De NX-wijziging zit dan helemaal achter de jumpers.
- Op een NX-board hoort niets op de schroefklemmen van P15/P16. De MOSFETs schakelen dan mee met
  de I2C-klok.

## 2. Poorten P1–P16: basisweerstand 10k → 47k (Advies)

Elke poortpin heeft 4k7 naar +5V, 220 Ω naar de TTL-header en **10k naar de basis van de NPN**
(R2203 bij P1, R2103 bij P15, enzovoort). Die 10k plus de Vbe trekken de pin in rust naar
0,65 + 4,35 × 10/14,7 ≈ **3,6 V**.

- Met **47k**: rust ≈ 0,65 + 4,35 × 47/51,7 ≈ **4,6 V**.
- De NPN verzadigt nog ruim: Ib ≈ 90 µA, en de collector hoeft alleen 0,5 mA (R?204 10k) te trekken.
- Dit geeft meer marge voor:
  - de NX-matrix: "hoog" ≥ 3,0 V, ingedrukt ≈ 1,1 V;
  - de I2C-bus (punt 1);
  - alles wat een TTL-header als ingang gebruikt.
- Alle 16 tegelijk aanpassen, zelfde footprint.
- Onderdeel: **C25819**, UNI-ROYAL 0603WAF4702T5E, 47k 1 % 0603. Bij JLCPCB een **Basic** part, met
  ~4,46 miljoen op voorraad (30-11-2026).

## 3. Bulk-elco op VCC (Moet)

Op VCC (na de brug) zit nu alleen keramisch: C901 22 µF, C301 470 nF en C1101 100 nF.

- De SM4007's per poort zetten de terugslag van een spoel **terug op VCC**. De brug laat geen stroom
  terug naar de voeding, dus die energie gaat in de condensatoren.
- Rekenvoorbeeld: een spoel van 10 mH die 2 A trekt, houdt 20 mJ vast.
  - In 22 µF: VCC gaat van 17 V naar **~46 V**. Dat kost de buck (21 V) en de AO3400 (30 V).
  - In 470 µF: naar **~19 V**.
- **Doe**: een elco van **470 µF 35 V** (of 2 × 220 µF) op VCC, **bij de uitgangsklemmen rechtsonder**.
  Daar komt de stroom vandaan en daar gaat hij heen.
- **Advies**: een TVS na de brug (bijvoorbeeld SMBJ24A) als vangnet. Dat kan pas als de buck meer dan
  21 V aankan (punt 5c); anders klemt de TVS te hoog om de buck te redden.
- **Optie**: een PTC of zekering in de POW-ingang (bijvoorbeeld 3 A). Die beschermt tegen een
  kortgesloten MOSFET of een kabelfout.

## 4. De 22 µF-condensatoren C901, C904, C905 (Moet)

- Onderdeel C45783 = **CL21A226MAQNNNE**. Dat is een **0805**, maar de footprint is `C_0603`.
  JLC plaatst een 0805 op 0603-pads.
- **C901 zit op VCC**: 25 V bij 17–22 V. Dat is te krap. Door de DC-bias blijft er bovendien maar een
  paar µF van over.
  - Vervang door **2 × 10 µF 50 V (1206)**, of 22 µF 35 V 1206.
- **C904/C905 (+5VA)**: zet de footprint op 0805, of kies een 22 µF 0603 van 10 V.
- **C907** (470 µF elco op +5VA) is **6,3 V**. Dat werkt, maar neem liever 10 V.

### Nieuwe onderdelen voor de buck (LCSC, 28-11-2026)

| Ref | Wordt | LCSC | Footprint (KiCad) | Voorraad / prijs |
|---|---|---|---|---|
| C901 (VCC) | 2 × 10 µF 50 V X5R, Samsung CL31A106KBHNNNE | **C13585** | `Capacitor_SMD:C_1206_3216Metric` | 117k / ~$0,03 |
| C904, C905 (+5VA) | 22 µF 25 V, het huidige onderdeel blijft | **C45783** | → `C_0805_2012Metric` (was 0603) | 346k |
| C907 (+5VA) | 470 µF **10 V** elco, KNSCHA RST470UF10V029 | **C4747954** | `CP_Elec_6.3x7.7` (blijft) | 166k / ~$0,03 |
| L901 | 10 µH molded, **7,8 A / Isat 8,5 A**, 30 mΩ, APV APH1040T100M | **C5349715** | `Inductor_SMD:L_APV_APH1040` | 12k / ~$0,19 |
| L901 (alternatief) | idem, Changjiang FXL1040-100-M | **C475915** | `Inductor_SMD:L_Changjiang_FXL1040` | 61k / ~$0,29 |
| nieuw, VCC-bulk (punt 3) | 470 µF 35 V elco, Honor RVT1V471M1010 | **C3350** | `CP_Elec_10x10` | 92k / ~$0,11 |

- Een **molded** spoel (1040) verzadigt geleidelijk. Dat is precies wat je wilt bij hiccup na een kortsluiting.
  Hij is wel ~11 × 10 mm, dus 3 mm groter dan nu.
- Een 8 × 8-spoel is geen optie. De stroomgrens van de MT2499A is **5,8 A** (datasheet), en geen enkele
  8040 bij LCSC haalt dat: de beste (CKNR8040Z) haalt een Isat van 5 A, de gangbare 3,6–4,1 A.
- De Bourns SRN8040-100M, waar de huidige footprint voor is, heeft een Isat van 3,4 A en er zijn er
  maar 3 van op voorraad.

## 5. Buck +5VA (MT2499A) en kortsluitvast maken

Wat er al goed is:

- Feedback: 0,925 V × (1 + (220k ∥ 150k)/20k) = **5,05 V**. Dat klopt.
- Volgens de datasheet (Rev1.0):
  - **cycle-by-cycle current limit** op 5,8 A (hoge schakelaar);
  - **hiccup**: zakt FB onder 70 % van 0,925 V, dan herstart het IC periodiek. Dat is uitdrukkelijk bedoeld
    voor een dode kortsluiting naar GND;
  - thermische uitschakeling bij 175 °C, soft-start van 1 ms, UVLO 4,2 V.

  Een kortsluiting op +5VA overleeft het IC dus.
- De datasheet geeft als R1 88,7k (aanbevolen ~100k) met R2 20k. Jouw 220k ∥ 150k = 89,2k doet precies
  dat.
- EN mag aan VIN: de abs max van allebei is 23 V.
- Heel goed ontwerp: de ATmega, CH340 en 6N137 hangen op de **aparte LDO-rail +5V**. Een kortsluiting
  op +5VA laat de logica dus leven.

Wat beter moet:

**5a. Spoel L901 (Moet).**
- CY75-10UH (C2929438): **2,31 A**, Isat niet opgegeven, 7,8 × 7 mm.
- De stroomgrens is 5,8 A. Bij overbelasting of kortsluiting verzadigt deze spoel dus ruim voordat het
  IC ingrijpt.
- Neem een 10 µH met **Isat > 5,8 A**: de molded APH1040 of FXL1040 uit de tabel (Isat 8,5 A).
  De datasheet vraagt 4,7–22 µH, met een DC-stroom van minstens 1,25 × de maximale belasting.

**5b. Bootstrap (Advies).**
- C902 (100 nF) en C903 (22 nF) staan **allebei** tussen BS en SW.
- De datasheet gebruikt **22 nF** (C2 in figuur 1). Houd C903 (22 nF) en zet C902 op DNP (niet bestukken).
  Laat de pads staan als reserve.

**5c. Vin-marge (Advies).**
- De MT2499A werkt van 4,5 tot **21 V**; de abs max is 23 V. De datasheet noemt ook een **OVP van 22 V**
  (typisch): daarboven stopt hij met schakelen.
- Met een 18 V-voeding plus pieken is dat weinig marge, en dan kun je ook geen zinnige TVS kwijt.
- Overweeg een buck met Vin tot 28–36 V (bijvoorbeeld TPS54202, 4,5–28 V, 2 A, hiccup). Dat is een
  kandidaat, nog niet gecontroleerd op JLC-voorraad en pinout.
- Als je 21 V houdt: zet in de handleiding "max. 16 V AC of 18 V DC".

**5d. Kortsluitvaste 5V-uitgangen (Advies, dit is het echte "short circuit proof").**
- De 5V-pinnen op de headers (+5VA) gaan naar de buitenwereld: servo's, sensors, dupont-kabels. Daar
  gaat het mis.
- Zet er een **stroombegrenzende high-side switch** tussen: **SY6280AAC**, LCSC **C55136** (SOT-23-5,
  2,4–5,5 V, 2 A, overstroom, kortsluiting, overtemperatuur, reverse blocking, ~120k op voorraad).
- Indeling:
  - **SW1**: 5V van de linker headers (J2803, J2804).
  - **SW2**: 5V van de rechter headers (J3003, J3004) en J2902 (extra 5V).
  - **Niet geschakeld**: DFPlayer, bluetooth, link-uitgang J3007, LED D203.
- Een kortsluiting op een header schakelt dan alleen die bank uit. De link naar de andere boards,
  de DFPlayer en de buck blijven werken. Het board herstelt zichzelf als de kortsluiting weg is.
- De stroomgrens stel je in met een weerstand op ISET. Zet hem op ~1,5 A per bank.
  **Haal de formule uit de datasheet**; ik meen I ≈ 6800 / RSET, maar dat moet je controleren.
- EN aan +5VA. 1 µF in, 10 µF uit.
- Goedkoper alternatief: een PTC per bank (1206, ~1,1 A hold). Die is trager en herstelt pas na
  afkoelen.

**5d2. Footprint van de PowerPAD (Advies).**
- De datasheet adviseert een land van **3,51 × 2,62 mm** voor de exposed pad. In de KiCad-footprint
  `TI_SO-PowerPAD-8` is hij maar 3,10 × 2,41 mm, kleiner dan de pad zelf (3,15–3,45 × 2,26–2,56).
- Maak een eigen kopie met een pad van 3,5 × 2,6 en zet er 4–6 via's in (0,3 mm boor) naar een dicht
  GND-vlak aan de onderkant. θJA is 50 °C/W, en dat haal je alleen met dat koper.
- De datasheet vraagt verder:
  - de lus Cin–VIN–GND zo klein mogelijk;
  - FB kort, en ver weg van SW en VOUT;
  - grote koperoppervlakken op IN, SW en vooral GND voor de koeling.

**5e. Gate-pull-ups naar +5VA (Advies, zie ook punt 6).**
- De 16 gate-pull-ups (R?204, 10k) hangen nu aan +5V (LDO).
- Op +5VA scheelt het ~8 mA in de LDO. Valt +5VA weg, dan gaan alle MOSFETs **uit**: veilig.

## 6. LDO +5V en USB (Moet)

**6a. USB voedt terug.**
- VBUS van J702 zit **direct** op +5V, en dat is ook de uitgang van de 78L05.
  - Met alleen USB: 5 V staat op de LDO-uitgang zonder ingangsspanning, dus omgekeerde stroom
    door de 78L05.
  - Met beide aangesloten: de LDO duwt stroom de PC in.
- **Doe**: een Schottky van VBUS naar +5V: B5819W (C8598, SOD-123) of SS14 (C2480, SMA).
- Op alleen USB krijgt de ATmega dan ~4,6 V. Dat is prima voor 16 MHz.

**6b. Dissipatie van de 78L05.**
- Belasting op +5V: ATmega ~10 mA, CH340 ~12 mA, 6N137 ~10 mA, 16 gate-pull-ups ~8 mA, en per actieve
  poort ~1 mA (4k7) → **40–55 mA**.
- Bij VCC = 17 V is dat (17 − 5) × 0,05 ≈ **0,6 W** in een SOT-89. Dan loopt hij tegen zijn thermische
  grens.
- **Doe**:
  - Gate-pull-ups naar +5VA (5e).
  - Een flink koperveld (≥ 2 cm², met via's naar GND) aan de tab.
  - Meet de temperatuur op het eerste board.
- **Optie**: 100 Ω in serie voor de LDO-ingang. Dat neemt een deel van de warmte over.

## 7. DCC-ingang (6N137) (Moet)

Aanname: op J301 komt het railsignaal (±12–22 V).

**7a. R301 (1k5, 0805) wordt te heet boven ~14 V.**
- Schakeling: J301 pin 1 → R301 → 6N137 pin 2 (LED-anode), pin 3 → J301 pin 2. D1001 (1N4148WS)
  zit antiparallel over de LED.
- Door R301 loopt dus in **beide** halve perioden stroom: via de LED en via D1001. Vermogen
  ≈ (V − 1)² / R.
- De 6N137 heeft minimaal ~5 mA nodig, aanbevolen 6,3–15 mA. Bij 12 V op de rails is
  **1k5 het maximum** (≈ 7 mA).
- 0805 (0,125 W, ~680 K/W naar de warmste plek), bij 25 °C omgeving:

| Railspanning | Vermogen | Warmste plek | Oordeel |
|---|---|---|---|
| 14 V | 0,11 W | ≈ 100 °C | binnen spec |
| 16 V | 0,15 W | ≈ 127 °C | 20 % boven spec |
| 18 V | 0,19 W | ≈ 154 °C | op het maximum |
| 22 V | 0,29 W | > 200 °C | stuk |

- **Doe**: R301 → **1k5 in 1206** (0,25 W). Veilig tot ~19 V railspanning, geen extra kosten.
- Ook G-schaal (22 V): **2 × 750 Ω in 1206, in serie**. 0,14 W per weerstand, en meer kruipweg.
- Check in het datasheet van C110020 de drempelstroom (IFT/IFH).

**7b. Ontkoppeling.**
- De 6N137 heeft geen eigen condensator; de datasheet eist er een.
- **Doe**: 100 nF direct op pin 8–5 van U1001.

**7c. De DCC-LED drukt het signaal omlaag.**
- D204 met R206 (3k3) hangt van DCC_TTL naar GND, en de pull-up is R1003 (10k).
- "Hoog" wordt dan 1,9 + 3,3k × 0,23 mA ≈ **2,7 V**, terwijl de ATmega ≥ 3,0 V wil. D2 leest dan
  buiten spec.
- **Doe**: draai de LED om, **van +5V via 3k3 naar DCC_TTL**. Hij brandt dan bij laag en belast het
  hoge niveau niet. Even veel licht, want DCC is symmetrisch.
- Of: R1003 → 1k.

## 8. Link, serieel, bluetooth, DFPlayer

**8a. Link-ingang (EL814) haalt RX niet laag (Moet).**
- RX (PD0) wordt in rust hoog gehouden door de **CH340-TXD via R705 (1k)**. De CH340 hangt op +5V,
  dus die staat altijd aan.
- Om RX onder 1,5 V te krijgen moet de EL814 **3,5 mA** trekken.
- De LED-stroom van de link is (5 − 1,2) / (1k + 220) ≈ 3,1 mA. Met CTR min 20 % is dat **0,6 mA**.
  Werkt het op de tafel, dan is dat geluk.
- **Doe**:
  - R705 → **4k7**: nodig is dan 0,75 mA, en programmeren via USB op 115200 werkt nog.
  - R3101 → **470 Ω**: IF ≈ 5,5 mA, dus minimaal 1,1 mA uit de opto.
  - Op de link (9600 baud) is de EL814 snel genoeg.

**8b. Bluetooth TX/RX (Check).**
- J2102 pin 4 = ATmega **TX**, pin 5 = ATmega **RX**.
- De gangbare HC-05-printjes (ZS-040) hebben de volgorde EN–VCC–GND–**TXD–RXD**–STATE. Dan zit
  module-TXD op ATmega-TX.
- Controleer dit met jouw module; waarschijnlijk moeten pin 4 en 5 omgewisseld worden.

**8c. DFPlayer RX (Advies).**
- U1301 pin 2 (RX) zit direct op de ATmega-TX, maar de DFPlayer is 3,3 V. De makers adviseren
  **1k in serie**.
- Dat voorkomt ook de bekende brom in de luidspreker.

**8d. Netnamen (Optie).**
- De hoofd-UART heet `/DFPlayer/Rx` en `/DFPlayer/Tx`. Hernoem ze naar `RXD`/`TXD`; dat leest beter.

## 9. ATmega-ontkoppeling (Advies)

- Nu is er één 100 nF (C202) voor VCC (pin 4 en 6) en AVCC (pin 18) samen. AREF (pin 20) zit nergens
  aan.
- **Doe**: 100 nF per VCC-pin, 100 nF op AVCC, en **100 nF van AREF naar GND**. Die laatste maakt
  analogRead op A6/A7 (ladder, NX-matrix) rustiger.

## 10. USB-C (Optie)

- Connector: **HRO TYPE-C-31-M-12**, LCSC **C165948**. De footprint zit standaard in KiCad 8:
  `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12`. Hij kost ~$0,17 en er zijn er ~377k op voorraad.
- **CC1 en CC2 elk een eigen 5,1k naar GND** (C23186). Niet gedeeld, anders levert een
  C-naar-C-lader geen 5 V.
- A6+B6 = D+, A7+B7 = D−, naar de CH340.
- VBUS via de Schottky uit 6a. Shield naar GND.

## 11. Layout

- **Moet**:
  - Buiten het board liggen nog **J2501** (audioklem), **D202/D203** en **R203/R204** (LEDs).
  - De **DFPlayer** overlapt met het montagegat rechtsboven en met R3001/R3101.
  - DRC-clearance:
    - spoor XO op 0,03 mm van pad 1 van Y701;
    - GND-via op 0,12 mm van pad 1 van Y201.
- **Voeding (Advies)**:
  - De ingang zit linksboven en VCC is rechtsonder nodig. Het probleem is vooral de **GND-retour** van
    de spoelen onder de ATmega door.
  - Beste oplossing: het vermogensblok (POW+DCC 4-polig, brug, buck, LDO, 6N137) **rechtsboven**, en
    VCC langs de rechterrand naar beneden. De DFPlayer en de audioklem gaan dan naar links.
  - Alternatief: VCC ≥ 2 mm langs de rand, de MOSFET-sources met een eigen brede GND terug naar de brug,
    en de logica-GND op één punt (sterpunt).
  - Een VCC-spoor van 2 mm op 1 oz kan ~3 A continu aan.
- **Klemmen (Advies)**:
  - Allemaal op dezelfde y (nu 71,0 tegen 69,47).
  - POW+DCC en prev+next elk als één 4-polige klem.
  - Laat ze evenveel over de rand steken.
- **LDO**: een koperveld aan de tab (6b).
- **Elco VCC**: bij de klemmen rechtsonder (3).

## 12. Wat al goed is

- De volledige brug met SS54's: de polariteit van POW maakt niet uit.
- Een aparte logica-rail (LDO) en randapparatuur-rail (buck).
- Uitgangen zijn **uit bij reset**: de pin is input, de 4k7 trekt hoog, de NPN geleidt en de gate is laag.
- Een terugslagdiode (SM4007) per uitgang.
- Een anti-parallelle diode over de LED van de 6N137.
- Auto-reset via DTR (CH340) en via bluetooth-STATE.
- A6/A7 hebben nu een 10k-pull-up (R2105/R2106). Daarmee is het connector board van NX weerstandsloos.
- NeoPixel (NX): D13 zit op ICSP pin 3 en +5V op pin 2. Voed de pixels zelf wel uit +5VA, niet uit de
  78L05.
