Tracee post-xKDiTz: native remaining-capacity normalization

Production candidate 4c801024f73d13bba858cb15d35c0c9f1cc07d65: restore 195408164f on current master and lower proven W22 remaining capacity with AND 32767 instead of modulo 16385. Native carry guards and reaching definitions prove 0 <= W22 <= 16384, so both operations preserve its exact value. Native registers, flags, ordered byte accesses and both exits remain. Fourteen focused semantic tests pass. Design sentence: I is a faithful 1:1 translation of native semantics without additional checks (kprog/docs/design.md:429).

195408164f capture: B42488/P0x3da8 has 96 call records, B43397/P0x3ec4 has 94, B53892/P0x4b7c has 80. At the heaviest head fp-352 has six forms and holds native W22; fp-64 has five. Within a reference fp-368 and R8 each have three forms, R0 and fp-8 each two. Full values and comparison with agenerr186/native-value-comparison.json are in native-value-comparison.json. Predecessor collection is complete; server 1922414 and collector 1923272 have exited.

Current status: running. Rounded call chain: pending B. Pipeline: {"state": "generation-running", "time": 1796671450.5798564}.


Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.

NEXT: Collect generation and the single changed-B load through pipeline.py, then read records.json, static-frame.json, vlog.txt and final result.md. Do not regenerate or repeat an indexed load.
Background PIDs: {"generate": "1934206", "loadserver": "1934870", "pipeline": "1935879"}. Expected outputs: /workspaces/kprog-raw/agenerr188/generate.done, static-frame.json, records.json, agenerr188-000-result.tar.gz, collection.done, instruction-evidence.json. Generation usually completes within 15 minutes; relay load within 5 minutes of dispatch.
Blockers: background completion pending.
