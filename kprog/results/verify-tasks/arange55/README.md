# Arm64 numeric copy cursor candidate

Candidate efa34f327a changes the eight-byte copy-region loop from a source cursor backedge to numeric iteration over length / 8 words. Each iteration reads and writes the same addresses in the same order and retains the source register and condition-flag updates. The candidate adds five production lines and removes two; its freeze-opening row adds one record line. Python syntax and diff checks passed. An exhaustive comparison over source lengths 0..4096 found identical word-transfer address sequences for all 4,097 lengths. This is a source-loop comparison, not a checker verdict.

The retained arange54 diagnostic names the differences at the measured copy sites: B12494 has 16 destination-pointer interval forms, while R2 at B12493 and B12494 is either zero or an eight-bit scalar in 0..255. B12492..B12495 each have 5,642 visits. The preceding counter spills at B11914 and B12782 have 80 distinct recorded scalar forms each. Those measurements and the earlier refusal remain attached to eeefa4b642. The candidate applies numeric iteration to the eight-byte copy-region template; its effect on those downstream measured states requires a new verdict and, if needed, a new capture.

Counts, accepted/refused, remain Tetragon 0/15 -> 0/15 and Tracee 0/6 -> 0/6. Both representatives retain their earlier refusal at B12437 after 16,777,217 processed instructions and the 480-byte rounded chain. Candidate frame size, bytecode comparison and verdicts are pending generation.

See result.md for the running job and exact continuation. Production remains unlanded in the arange51 worktree; its earlier candidates 3c3bb3e770 and eeefa4b642 remain there too.
