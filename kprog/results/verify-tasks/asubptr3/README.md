# Arm64 Tracee frame lowering

Seven requests were generated at the candidate recorded in programs.tsv. All frames fit the 512-byte limit. Tracee accepted/refused remains 0/7 before and 0/7 after, with six first loads and one retained-index association. The candidate contains 69 added production lines in kprog/verifier_shaping.py.

result.md records the exact continuation. programs.tsv records per-request frames, bytecode comparisons, source and verification commits, checker instructions and retained logs. Each post-*-evidence.json associates its first refusal with the source instruction and checker state. check.py and check.log cover the fixed-base rewrite and six cases that retain their storage. offline-frame.json records the eleven-cell, 568-to-480-byte first-request MIR measurement.

The base slot is private, receives its last definition in the entry block and has no writes elsewhere. Each rebuilt slot has a full reaching store before every read. The lowering reloads the same base and applies the same constant offset, preserving each effective address. Partial reads, unknown reaching definitions, variable offsets and clobbered registers retain their cells.

Production landing awaits an acceptance gain. The saved worktree patches preserve the zero-test candidate and frame lowering.
