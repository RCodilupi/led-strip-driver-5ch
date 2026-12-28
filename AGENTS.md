# Repo conventions — instructions for AI agents

## Structure
- `hw/` — KiCad project (root + 5 `channel.kicad_sch` sheets) and `hw/sim/` (LTspice + Python scripts)
- `fw/` — ESP32 firmware (when it exists)
- `config/` — ESPHome yaml (when it exists)
- `production/` — generated production outputs (git-ignored)

## Rules
1. **Hardware trunk**: `hw/` is the only live KiCad project, it evolves on `main`.
2. **HW revisions = tags, not folders or branches**: at each PCB order create an
   annotated tag `hw/rev-X` (first: `hw/rev-A`) with date, quantity, known issues.
   To reopen an old rev: `git worktree add ../rev-X hw/rev-X`.
3. **Branches only for software**: gitflow branches (`feature/`, `release/`, `hotfix/`)
   may modify ONLY `fw/` and `config/`, never `hw/`.
4. **KiCad files do not merge**: `.kicad_sch`/`.kicad_pcb` are text but automatic
   merging is impractical — treat them as snapshots, do not merge them.
5. **Verify before committing**: after any change to KiCad files, open the project
   in KiCad and run ERC/DRC.
6. **Never commit**: `*-backups/`, `~*`, `*.lck`, `_autosave-*`, `*.kicad_prl`,
   LTspice outputs (`*.raw`, `*.log`, `*.net`, `*.db`), `__pycache__/`.
7. **FW releases**: tag `fw/vX.Y.Z` on `main` after merging the release branch.
8. **Documentation**: project knowledge lives in `docs/` (English, public
   technical data only, no personal data). Keep it in sync with every design
   change (components, values, topology).
9. **Session startup**: before starting any new task, read `README.md`, this
   file and `docs/` to load the project context.
