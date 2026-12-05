# Arm64 Tetragon source-index continuation

Tetragon retained acceptance is 0/16 before and 0/16 after. Two representatives were generated from a52566867f27e4019a8dae180518ddd2e9fce08c: post-BZEDvA and post-JJoagQ. Both objects differ from atetframe18 round2 by bsame.py. Both have an 856-byte main frame, rounded to 864 bytes, and zero subprogram calls. No baseline load was started because the frame exceeds 512 bytes.

Static stack evidence identifies post-BZEDvA B1166 at offset -520, deepest B180127 at -856; post-JJoagQ B1056 at -520, deepest B132448 at -856. These are object instruction indices, not newly observed checker refusals. baseline-frames.json, baseline-stack-evidence.json and baseline-comparison.json retain the measurements, comparisons and generation source identities.

Candidate e796a52d9cfc91d1e36e31205662412d5ad58f62 adds 11 header lines and one freeze-open.tsv row. It materializes the unchanged dynamic native source base at each stack read/write before deriving indices. It follows design.md lines 526-528, mapping native stack pointer semantics one-to-one to the existing checked pointer operations. Addresses, widths, tag routing and constant-base lowering stay the same. git diff --check passed; the complete diff was reviewed. The candidate remains in worktree atetframe20 and has not landed. Candidate generation and its frame effect are pending.

frames.py is the corrected frame-measurement script; the prior raw script had a broken newline literal. No checker claims or loads were performed. Earlier verdicts remain with their objects. This receipt records the baseline measurement and running candidate job; the compiler fix is incomplete.
