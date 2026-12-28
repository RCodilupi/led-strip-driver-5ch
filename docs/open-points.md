# Open points

Pending tasks and known limitations. Update this file as items are completed.

## Hardware
- [x] Annotate the exact manufacturer P/Ns in the KiCad `Value` fields
  (done 2026-12-28: Q2 = `IRLML0060TRPBF`, Q1 = `PMBT3904`, D1 = `BZT52C12`;
  SOT-23 footprint assigned to Q1; datasheet links added). Master list:
  `components.md`.
- [ ] Verify the zener clamp voltage on the real BZT52C12 V-I curve at ~1.2 mA
  (the simulation uses a Diodes model approximation; the clamp current is below
  the 5 mA datasheet test current).
- [ ] Verify NPN storage / switching times on hardware (simulation models are
  Diodes approximations of the Nexperia/onsemi parts actually used).
- [ ] Run ERC/DRC in KiCad before the first PCB order (AGENTS.md rule 5).
  ERC and DRC passed clean on 2026-12-28 (DRC with no exclusions); re-run at
  order time. Note: 4 ERC checks are currently disabled in the project
  (`single_global_label`, `four_way_junction`, `simulation_model_issue`,
  `footprint_filter`) — review whether this is intentional.
- [ ] **Accepted deviation (2026-12-28)**: silkscreen graphic lines inside
  footprints are 0.12 mm vs the 0.15 mm minimum declared by JLCPCB/PCBWay.
  KiCad DRC does not check graphic line widths inside footprints. To be
  validated by the fab's automatic check at gerber upload; if flagged, fix in
  the Footprint Editor (set silk lines to 0.15–0.2 mm and update footprints
  on the board) or exclude the silk layers from the gerber plot.
- [ ] Create the annotated tag `hw/rev-A` at the first PCB order (AGENTS.md
  rule 2), freezing the sources the gerbers are generated from.

## Firmware
- [ ] Create `fw/` (ESP32 firmware) and `config/` (ESPHome yaml); fill in the
  "Firmware ↔ hardware compatibility" section of `README.md`.
- [ ] Remember the inverted logic (GPIO low = LED on) and the hi-Z fail-safe
  off state (ADR-005).
- [ ] At 5 V input and low duty cycles, evaluate ~8 µs firmware compensation
  of the turn-on delay (see `design-notes.md`).

## Repository hygiene
- [ ] Legacy project copies outside this repository are not versioned: all
  work happens in this repo to avoid divergence.
- [ ] Delete the local KiCad backup zips (`hw/*-backups/`, git-ignored) once
  the git history is trusted.
