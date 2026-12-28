# led-strip-driver-5ch

5-channel PWM driver for RGBCWWW LED strips: power stage
(MOSFET + NPN driver) controlled by an external ESP32. 5/12/24 V input.

## Structure
- `hw/` — KiCad project (root schematic + 5 `channel.kicad_sch` sheets) and `hw/sim/` (LTspice sources + Python scripts)
- `fw/` — ESP32 firmware (when it exists)
- `config/` — ESPHome yaml (when it exists)
- `production/` — gerbers/BOM generated at order time (git-ignored)

## Documentation
- `docs/requirements.md` — design requirements and constraints
- `docs/components.md` — BOM with exact manufacturer part numbers and selection rationale
- `docs/design-notes.md` — electrical analysis and simulation results
- `docs/decisions.md` — dated decision log (ADR style)
- `docs/open-points.md` — pending tasks and known limitations
- `hw/sim/README_simulation.txt` — LTspice simulation documentation

## Status and revisions
In development, never ordered. At each PCB order: commit + annotated tag `hw/rev-X`
(the first will be `hw/rev-A`), freezing the sources the gerbers are generated from.
To reopen an old revision: `git worktree add ../rev-X hw/rev-X`.

## PCB orders
| date | rev | qty | notes |
|------|-----|-----|-------|
| — | — | — | no orders yet |

## Firmware ↔ hardware compatibility
(to be filled in when the firmware exists)

## License
Hardware (schematics, PCB) under CERN-OHL-S v2 — see `LICENSE-hardware.txt`.
Software, scripts and documentation under MIT — see `LICENSE`.
