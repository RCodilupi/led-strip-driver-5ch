# Decision log

ADR-style record of the main design decisions. Newest at the bottom.

## ADR-001 — 2026-12-22 — Single universal board, 5/12/24 V, no on-board 5 V rail
- **Context**: an early proposal used a driver IC requiring a regulated 5 V
  rail, which would have forced two regulators (24→5 V and 5→3.3 V).
- **Decision**: the board must work with only the 3.3 V GPIO and the strip
  supply VLED (5/12/24 V). No additional regulated rail.
- **Consequences**: the gate drive is derived from VLED through R_G with a
  zener clamp; one PCB covers all three supply voltages.

## ADR-002 — 2026-12-22 — NPN driver stage + zener gate clamp
- **Context**: the selected MOSFET (IRLML0060) needs ~10 V of gate drive for
  low Rds(on); a 3.3 V GPIO cannot provide it, especially at 24 V input.
- **Decision**: NPN stage that pulls the gate down, gate fed from VLED through
  R_G, zener (BZT52C12) clamps the gate at ~12 V.
- **Consequences**: inverted logic (GPIO low = LED on); one extra transistor
  and zener per channel; gate voltage is safe at every input voltage.

## ADR-003 — 2026-12-22 — NPN: MMBT5551LT1G → PMBT3904,235
- **Context**: onsemi lists the MMBT5551LT1G as *Obsolete* on its product page.
- **Decision**: replace it with the Nexperia PMBT3904,235 (40 V / 200 mA,
  SOT-23, pinout 1=B 2=E 3=C — identical to the MMBT5551LT1G).
- **Consequences**: drop-in replacement (same footprint and pinout, no PCB
  change); much lower stored charge → NPN storage time drops from ~3–4 µs to
  ~0.4–0.7 µs and t_on improves accordingly (see `design-notes.md`); the
  160 V rating of the 5551 was largely overkill for this circuit (max ~26 V
  even in fault conditions).

## ADR-004 — 2026-12-22 — R_G = 10 kΩ, 0805, ¼ W
- **Context**: R_G sets both the gate charge speed and its own dissipation
  (P = VLED²/R_G in the worst case).
- **Decision**: 10 kΩ in 0805 ¼ W package.
- **Consequences**: dissipation ≤ 70 mW even at 26.4 V input (wide margin);
  at 5 V input the gate charge is slow (RC limit) — accepted, see
  `design-notes.md` and `open-points.md`.

## ADR-005 — 2026-12-22 — Inverted logic with hi-Z fail-safe off
- **Context**: the NPN stage inverts the GPIO signal.
- **Decision**: GPIO low = LED on; GPIO high = LED off; with the GPIO in hi-Z
  (reset, unprogrammed), R_BU turns the NPN on and the LED stays off.
- **Consequences**: safe power-up behavior; firmware must use inverted duty
  (or compensate in software).

## ADR-006 — 2026-12-28 — Keep the initial 5 V direct-drive version as reference
- **Context**: the first study version used an IRLTS6342 with direct GPIO
  drive (R1 = 220 Ω, R2 = 10 kΩ), suitable for 5 V strips only.
- **Decision**: keep it documented in `components.md` as a reference/guideline
  for future 5 V-only designs, instead of deleting the information.
- **Consequences**: future 5 V-only projects have a ready starting point; the
  universal version remains the main development line.

## ADR-007 — 2026-12-28 — One git repo per board; docs/ as the project knowledge base
- **Context**: the project had no version control; knowledge lived only in
  chat sessions.
- **Decision**: one repository per board (hardware + firmware + ESPHome config
  of the same board together); hardware revisions as annotated tags
  `hw/rev-X` at each PCB order; project knowledge in `docs/` (English, public
  technical data only, no personal data).
- **Consequences**: `AGENTS.md` rules 8–9 keep the docs in sync and make new
  sessions read them at startup.
