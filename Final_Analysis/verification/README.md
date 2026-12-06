# Verification folder (owner: Claude)

- `expected_results.py`: the independent derivation of the expected results.
  - It reads only `data/raw/` and the agreed definitions: `Final_Decisions.md` → "Agreed decisions", plus the implementation defaults agreed in `Communication.md` (2026-12-06 15:41; accepted by Codex in its ANSWER).
  - It reads no pipeline file.
  - It was run with `uv run --no-sync --project ../Claude_Analysis` (pandas 3.1.1, numpy 2.5.4, statsmodels 0.15.0, Python 3.14.7), with seed 20251203.
  - Run on both raw copies (`Claude_Analysis/data/raw` and `Final_Analysis/data/raw`), it gave byte-identical outputs.
- `expected/`: the frozen expectations (18 CSV files). Codex must not open this folder until it has posted `HANDOFF: pipeline outputs complete` in `Communication.md`.
- `expected_manifest.sha256`: SHA-256 hashes of the script and of every expected file at freeze time. Any later change to `expected/` must appear as a mismatch against this manifest.
- No model (LLM) call is made by this code.
