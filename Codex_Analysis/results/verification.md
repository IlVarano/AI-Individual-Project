# Verification

05_verify.py produced [verification_checks.csv](verification_checks.csv) from the raw inputs and output files. Each check stops execution on failure.

**PASS — Raw integrity.** Both SHA-256 digests match the independent pre-analysis fingerprints in raw_hashes.csv.

**PASS — CPI merge, keys and arithmetic.** Matched all 15,131 in-scope IDs and release years. Decimal arithmetic from raw inputs reproduced every eligible price and ratio. Ineligible outcomes were empty. See independent_examples.csv.

**PASS — Sample construction and annual medians.** All 20 annual denominators and four median series match independent raw-data groupings. All main selection counts reconcile.

**PASS — Sensitivity selections.** Rebuilt every endpoint sample, including Normal products, pooled percentile bounds and three-year windows. Counts, medians and percent changes match comparisons.csv.

**PASS — Adjusted trend.** Within-theme demeaning and NumPy least squares independently reproduce the adjusted year coefficient in models.csv.

**PASS — Presentation content and export.** Parsed all PowerPoint XML, matched every slide title, statement and source to the table-driven manifest, and matched embedded chart bytes to the result PNGs. All six slide previews opened.

**PASS — Deliverable inventory.** Required result tables, text files, images, slide manifest, derived data and PowerPoint opened. Independent numerical checks are reported above.

Visual review used the rendered slide previews. This review covers the export layout; rendering can vary with the installed PowerPoint fonts. Changing price coverage and heterogeneous pieces remain interpretive limitations.
