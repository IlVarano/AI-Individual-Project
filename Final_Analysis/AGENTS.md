# Agent instructions

- Never modify anything in `data/raw/`.
- After every filter, merge or drop, print the number of rows and the reason.
- Every number in a write-up comes from a file in `results/`; name the script that made it.
- Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make.
- Fix random seeds, and log the prompt, output and model name of every model call.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.
- Work only inside this project folder. Use only the files in this folder and the current conversation; do not use information from conversations outside this project. 
- Run Python with `uv run`.
- Scripts go directly in `src/`, numbered in run order (`01_clean.py`, `02_describe.py`, ...).
- Save cleaned or merged data in `data/derived/` and final tables, figures and presentations in `results/`.
- Internet access may be used for documentation, methodological guidance and verification. Do not add external quantitative data unless the source, reason and integration method are documented.

## Final project coordination

Read Communication.md first and use its append-only message format. Follow the adopted Agreed decisions in Final_Decisions.md. The reciprocal analyses and their reviews are documented inputs to this project. Record any new methodological question in Communication.md before implementing it.
Codex owns the analytical pipeline. Claude owns verification/. Follow the two handoffs and observation restrictions in Communication.md. Preserve the authored decision record and historical logs on reruns. Keep generated results traceable to their producing scripts. Verification failures must cause a nonzero exit.