# Erdős–Ginzburg–Ziv constant of (Z/6)^4: s(C_6^4) = 85

Calculation and writing assisted by AI Assistant.

Known before: 85 <= s(C_6^4) <= 89.  This folder contains a computer-assisted
proof that no sequence of length 88, 87, 86 or 85 over C_6^4 is free of 6-term
zero-sums.  With the known length-84 example this gives s(C_6^4) = 85.
Every SAT case was solved by one program and checked by a second, independent
one; the case reductions were re-implemented independently as well (see
NOTES.md).

* NOTES.md - the argument step by step and the results
* README.ko.md - Korean summary
* code/ - Python code (needs python-sat, numpy)
* certs/ - lazy-clause certificates for the main length-88 case
* cases/ - per-configuration SAT results (jsonl)
* checks/ - logs of the independent re-checks
