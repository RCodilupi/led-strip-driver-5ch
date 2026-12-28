# Components — BOM master

Exact manufacturer part numbers. **Reference designators match
`hw/channel.kicad_sch`** (the channel sheet, instanced 5× — one per channel).
Public sources only; no personal purchase or stock data.

## Universal version (5/12/24 V) — per channel

| Ref | Function | Schematic Value | Manufacturer P/N | Package |
|-----|----------|-----------------|------------------|---------|
| Q2 | N-MOSFET 60 V, logic level — low-side switch | `IRLML0060TRPBF` | **IRLML0060TRPBF** (Infineon) | SOT-23 |
| Q1 | NPN driver 40 V / 200 mA — pulls the gate down | `PMBT3904` | **PMBT3904,235** (Nexperia) | SOT-23 |
| D1 | Zener 12 V — gate clamp | `BZT52C12` | **BZT52C12** (Diotec) | SOD-123F |
| R3 | R_G — gate feed from VLED | `10k` | generic, 0.25 W | 0805 |
| R4 | R_PD — gate pull-down | `330k` | generic | 0603 |
| R1 | R_B — base series resistor from GPIO | `2.2k` | generic | 0603 |
| R2 | R_BU — base pull-up to VLED (hi-Z fail-safe off) | `150k` | generic | 0603 |

Notes:
- **Q2 (MOSFET)**: chosen after IRLML6344 proved unavailable at the usual
  supplier (long lead times) and AO3422 was not stocked at Mouser. The
  IRLML0060 needs more gate drive than a 3.3 V GPIO can provide at 24 V
  input, hence the Q1 driver stage with the D1 clamp.
- **Q1 (NPN)**: the schematic Value is `PMBT3904`; the full ordering P/N is
  **PMBT3904,235**. Pinout 1=B, 2=E, 3=C — identical to the previously used
  MMBT5551LT1G, so it is a drop-in replacement (same footprint, no PCB
  change). Second source: Diodes `MMBT3904-7-F`. Replaces MMBT5551LT1G, which
  onsemi lists as **Obsolete** (see `decisions.md`, ADR-003).
- **D1**: Diotec BZT52 series datasheet (https://diotec.com/request/datasheet/bzt52c2v4.pdf,
  covers BZT52C2V0…BZT52C75): package **SOD-123F** (mechanically compatible
  with the `D_SOD-123` footprint used in the schematic), Ptot 500 mW, test
  current 5 mA, BZT52C12 Vz = 11.4–12.7 V, marking "5D". At 24 V input the
  clamp current is ~1.2 mA, below the 5 mA test current — verify Vz on the
  real V-I curve (see `open-points.md`). The package varies by manufacturer:
  always check the exact P/N purchased (Nexperia/Vishay/MCC BZT52C12 are also
  SOD-123; the SOT-23 alternative is BZX84C12).
- **R3 (R_G)**: worst-case dissipation with Q1 on and LED off is
  P = VLED²/R_G = 57.6 mW @ 24 V, 69.7 mW @ 26.4 V → 0805 ¼ W gives a wide
  margin. Lower values speed up the gate charge but increase dissipation
  (e.g. 2.2 kΩ would dissipate ~260 mW @ 24 V, exceeding ¼ W).

## Initial 5 V study version (reference / guideline)

Kept as a reference for future 5 V-only designs — the simplest possible
channel (functional names only; this version has its own old schematic, not
in this repo):

| Function | Part | Manufacturer P/N | Package |
|----------|------|------------------|---------|
| Low-side switch, direct 3.3 V GPIO drive | N-MOSFET logic level | **IRLTS6342TRPBF** (Infineon) | SOT-23 |
| Gate series resistor | 220 Ω | generic | 0603 |
| Gate pull-down | 10 kΩ | generic | 0603 |

No driver stage, no zener. Superseded by the universal version for
multi-voltage support, but documented here as a starting point for 5 V-only
projects (see `decisions.md`, ADR-006).

## Selection history (public sources)
- **IRLML6344**: unavailable at the usual supplier (extremely long lead times) → discarded.
- **AO3422**: not stocked at Mouser → discarded.
- **MMBT5551LT1G (onsemi)**: listed as *Obsolete* on the onsemi product page
  → replaced with PMBT3904,235 (ADR-003).
- **IRLML0060 vs IRLTS6342**: the 0060 needs the driver stage but supports
  24 V input with the zener clamp → chosen for the universal version.
