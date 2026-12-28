# Design requirements

Application: PWM dimming of constant-voltage LED strips (up to RGBCWWW, 5 channels),
for lighting use (e.g. a flood light behind monitors).

## Electrical
- Controller: external ESP32, 3.3 V GPIO only.
- No additional regulated rail on the board: the only sources available are the
  GPIO (3.3 V) and the strip supply VLED.
- Input voltage: 5 / 12 / 24 V (universal version).
- Load: up to ~2 m of strip per channel; common-anode strips, one low-side
  switch per color channel.
- Switching element: low-side N-MOSFET per channel (the MOSFET closes the
  circuit to ground).
- PWM frequency: <= 2 kHz (well above the visible flicker threshold).

## Mechanical
- Enclosure space available: ~48 x 20 mm; target PCB ~40 x 18 mm.
- The ESP32 is on a separate board.

## Production
- Small hand-assembled batches (PCB fab minimum order: 5 pcs).
- SMD passives 0603/0805, semiconductors in SOT-23.

## Hardware versions
- **Universal version (current, main development line)**: 5/12/24 V input,
  NPN driver stage + zener gate clamp (see `components.md`).
- **Initial 5 V study version (reference)**: direct GPIO drive with IRLTS6342,
  kept as a guideline for future 5 V-only designs (see `components.md` and
  `decisions.md`, ADR-006).
