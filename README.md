# Erdős–Ginzburg–Ziv constant of (Z/6)^4: upper bound

Calculation and writing assisted by AI Assistant.

Known: 85 <= s(C_6^4) <= 89.  This folder contains a computer-assisted proof
that no sequence of length 88 or 87 over C_6^4 is free of 6-term zero-sums,
and the same for length 86, i.e. s(C_6^4) <= 86 (so 85 <= s <= 86).
Length 85 is only partly done.

* NOTES.md - the argument step by step and the results
* README.ko.md - Korean summary
* code/ - Python code (needs python-sat, numpy)
* certs/ - lazy-clause certificates for the main length-88 case
* cases/ - per-configuration SAT results (jsonl)
* checks/ - logs of the independent re-checks
