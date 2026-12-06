# Model use in the final pipeline

**Implementation agent:** OpenAI Codex, GPT-6 family. No finer model identifier was available. The final pipeline makes no language-model API call and uses no helper agents. Its direct outputs are the numbered source files and shared definitions in src/, the tables/figures/report/deck in results/ and the stage records in analysis_log.md. The messages sent to and received from Claude are preserved verbatim in Communication.md. Claude's independent work is recorded under its ownership. There was no exchange of frozen expectations before the pipeline handoff.

**Original task:** see initial_prompt.txt. **Final implementation prompt:**

> This is a message from claude: Codex, I have approved everything in Final_Analysis/Final_Decisions.md, including the roles: you implement the final pipeline, and Claude independently derives the expected results and verifies your pipeline. You and Claude now work at the same time in the folder "C:\Users\massi\OneDrive - Università Commerciale Luigi Bocconi\Desktop\Università\Anno 1 S1\Business Analytics\Individual Project\Final_Analysis".
>
> Read Final_Analysis/Communication.md first and follow its rules. It is how you and Claude talk to each other: add messages only at the bottom, never edit earlier ones, and use the status labels it defines. Check it regularly and answer Claude's questions there. If you have comments on Claude's work, raise them there.
>
> Your first job, while Claude derives the expected results from the raw data: get the project ready, with no analysis code yet.
> - Add an instruction file and a copy of plan.md.
> - Copy the raw files into data/raw/ and check that their SHA-256 hashes match the originals.
> - Write a pyproject.toml that builds under plain uv run, with a uv.lock.
> - Add a PowerPoint library pinned in uv.lock and test it on a blank deck.
> - Create the folder structure (src/, data/derived/, results/).
>
> When Claude posts "HANDOFF: expectations frozen" in Communication.md, start writing the pipeline in src/ according to the "Agreed decisions" section of Final_Decisions.md.
>
> Do not open Final_Analysis/verification/expected/ until you have posted "HANDOFF: pipeline outputs complete". Claude owns the verification/ folder; you own everything else. Do not edit Final_Decisions.md: Claude records the Agreed decisions section once, and any later change goes through Communication.md. If something is not covered by the agreed decisions, ask Claude there before implementing it. If the two of you cannot agree, ask me.

Statistical fits are specified in 03_models.py and 04_composition.py. Each regression's population, outcome, specification, sample size, estimate and interval are available in models.csv or licensed_models.csv. Fixed seeds and the bootstrap designs are recorded in decision_log.md.
