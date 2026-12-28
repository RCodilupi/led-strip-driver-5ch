# Design notes — universal version (5/12/24 V)

Full simulation documentation: `hw/sim/README_simulation.txt`.
Decision history: `decisions.md`. Reference designators match
`hw/channel.kicad_sch` (Q1 = NPN driver, Q2 = MOSFET, D1 = zener,
R1 = R_B, R2 = R_BU, R3 = R_G, R4 = R_PD).

## Topology (per channel)

```text
VLED ── R3 (10k) ──┬── gate of Q2 (IRLML0060)
                   ├── D1 (BZT52C12) ── GND   (cathode at gate)
                   ├── R4 (330k) ── GND
                   └── collector of Q1 (PMBT3904)
GPIO ── R1 (2.2k) ── base of Q1;  R2 (150k) from base to VLED
Q2 source ── GND;  Q2 drain ── channel output (strip cathode)
```

Low-side switching: the strip anodes are common and tied to VLED; each
MOSFET closes one color channel to ground.

## Logic (inverted, with hi-Z fail-safe)

| GPIO | Q1 (NPN) | Gate of Q2 | LED |
|------|----------|------------|-----|
| high (3.3 V) | on | ~0 V | **off** |
| low (0 V) | off | charges via R3 | **on** |
| hi-Z | on (via R2) | ~0 V | **off** (fail-safe) |

## Gate drive voltages (simulated)

| VLED | Gate voltage | Note |
|------|--------------|------|
| 5 V | ~4.7–4.85 V | R3/R4 divider; zener off |
| 12 V | ~11.3–11.7 V | zener barely conducts |
| 24 V | ~11.85 V | zener clamp at ~1.2 mA |

## R3 (R_G) power dissipation

Worst case (Q1 on, LED off, gate at 0 V): P = VLED²/R3.
- 57.6 mW @ 24 V, 69.7 mW @ 26.4 V → 0805 ¼ W chosen with wide margin.
- Trade-off: lower R3 charges the gate faster but dissipates more
  (2.2 kΩ would be ~260 mW @ 24 V, over ¼ W).

## Switching times (LTspice, Diodes models — approximations)

| Time | 5 V | 12 V | 24 V |
|------|-----|------|------|
| NPN storage (Vbe < 0.6 V) | 0.43 µs | 0.58 µs | 0.73 µs |
| t_on (I_LED at 50%) | 8.8 µs | 2.5 µs | 1.4 µs |
| t_on (gate > 4.5 V) | 15.4 µs | 3.3 µs | 1.8 µs |
| t_off (I_LED at 50%) | 0.05 µs | 0.08 µs | 0.08 µs |

With the previous NPN model (MMBT5551) the storage time was 3.1/3.3/3.9 µs
and t_on 9.6/4.8/4.4 µs: the PMBT3904 die stores much less charge
(see `decisions.md`, ADR-003). Turn-off is always fast because the NPN
actively discharges the gate.

At 5 V input the turn-on is dominated by the gate charging through R3 = 10 kΩ
toward only ~4.85 V (RC limit), not by the transistor.

## PWM behavior at 2 kHz (500 µs period)

Measured with `hw/sim/sweep_pwm.py` (effective duty = average LED current /
steady-state on current):

- The error is a constant **time** offset ≈ t_on, not a percentage: the
  response is linear from ~5% duty upward.
- **12/24 V input**: error ≤ 0.5 percentage points with the PMBT3904; the
  output already works at 1% commanded duty (e.g. 0.87% effective at 24 V).
- **5 V input**: offset ~1.4 pp; below ~2% commanded duty the output is
  compressed or off. Mitigation: firmware compensation (~8 µs longer
  GPIO-low time) — the ESP32 LEDC resolution at 2 kHz is more than sufficient.

Full tables: `hw/sim/README_simulation.txt`, section 6.
