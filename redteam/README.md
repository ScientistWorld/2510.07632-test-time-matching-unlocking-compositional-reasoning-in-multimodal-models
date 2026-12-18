# Red-team harnesses

- `redteam/hardened/`: the current harness. It runs the reference, variants and shortcuts through the current hidden test (`scripts/evaluate_test.sh`). Run `bash redteam/hardened/run_all.sh`. Results are in `redteam/hardened/summary.md`, and the write-up is `HARDENING.md`.
- `redteam/<case>/`, `redteam/lib/`, `redteam/run_all.sh`: the earlier audit described in `REDTEAM.md`. These target the removed pickle artifacts and the old evaluator, so they no longer run against the current gym. They are kept for the record only.
