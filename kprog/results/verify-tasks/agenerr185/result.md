Tracee post-xKDiTz: native-width copy successor

Candidate a8e1c772336ee67f74fcaac6e85f7b07a263a295 restores 9674a6d70a on current master and preserves current table, masked-field and copy-gap lowering. The successor remains a native 64-bit value through byte-zero and bound exits. Native values, access order, flags and exit precedence are preserved. Fourteen focused semantic tests pass. Design sentence: I is a faithful 1:1 translation of native semantics without additional checks.

The heaviest reference head is B41164/P0x3c8c with 98 call records. R8 has three forms, fp-360 has three forms, and R0 and fp-8 have two each. native-value-evidence.json records every form and its native source. B41152 maps the successor ADD to the differing R8. fp-360 maps to the W18 copy-byte and memory/fault scratch; R0 and fp-8 are generated iterator bookkeeping.

State: generation-running; request status: generation-running. Rounded call chain: pending bytes. Comparison, claim and per-B verdict: records.json. Verification source: a8e1c772336ee67f74fcaac6e85f7b07a263a295.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.
Production: candidate committed; landing/drop status in pipeline-state.json.
NEXT: Read generate.done and pipeline-state.json. Complete only missing comparison, frame accounting, claim, first load, collection and landing/drop. The background pipeline performs those steps; retain existing claims and verdicts.
Background PIDs: {"generate": "1879207", "loadserver": "1880229", "pipeline": "1880753"}. Expected outputs: /workspaces/kprog-raw/agenerr185/generate.done, static-frame.json, records.json, agenerr185-000-result.tar.gz, collection.done. Generation is expected within 15 minutes of start; a relay load is expected within 5 minutes after dispatch.
Blockers: none recorded; generation/load pending.
