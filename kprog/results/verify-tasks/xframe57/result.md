# Fixed-base reconstruction groups

Five groups covering all 80 xframe51 pointer-cell witnesses were measured. The experiment reconstructed a read only when all reaching machine definitions agreed on the same fixed address or immediate. It replaced 176 Tracee reads and 211 Tetragon reads, removed zero whole cells, and reduced neither frame. No group was retained. Production changes and landings: zero. Checker claims, loads and new verdicts: zero. The worktree was saved and dropped at 2026-12-05T13:23:20Z; no background job from this task remains.

| Application / pilot | Accepted before -> after | Retained xframe52 frame / chain | New replay frame / chain |
| --- | --- | --- | --- |
| Tracee / post-MtIuQx | 0/1 -> 0/1 | 640 / 640 B | 640 / 640 B |
| Tetragon / post-6yvtCV | 0/1 -> 0/1 | 728 / 736 B | 1016 / 1024 B |

These are named-pilot counts. Cohort sizes remain Tracee 19 and Tetragon 33; application and cohort census counts were not refreshed. Every prior B keeps its recorded verdict. The replay objects are different from xframe52 according to bsame.py and have no checker verdict. Both rounded chains exceed 512 B.

| Group | Request | Cells | Examined reads | Reconstructed reads | Frame before -> after | Rounded chain after |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | post-MtIuQx | 2 | 757 | 0 | 640 -> 640 B | 640 B |
| 2 | post-MtIuQx | 2 | 751 | 0 | 640 -> 640 B | 640 B |
| 3 | post-MtIuQx | 26 | 9784 | 176 | 640 -> 640 B | 640 B |
| 4 | post-6yvtCV | 2 | 466 | 0 | 1016 -> 1016 B | 1024 B |
| 5 | post-6yvtCV | 48 | 9961 | 211 | 1016 -> 1016 B | 1024 B |

`groups.tsv` names every slot and its xframe51 source-root family. `slot-evidence.jsonl` has one row per cell, its machine-read count, reconstructed-read count and removal result. All 80 cells and 21,719 reads were analyzed; unsupported-access cells: zero. The grouping uses store-source families, not mutually exclusive execution paths. Each group includes auxiliary reloads and memory-load dependencies. The fixed-address/immediate analysis leaves those captured values unchanged. Remaining tag/path-specific reconstruction is a follow-up, not a result established by this experiment.

The xframe50 original MIR named by the witnesses had been removed, and xframe52 scratch retained only its small fixture. The session recovered machine inputs through the worktree's unmodified compile_simulator_from_frontend path, using the retained xframe54 frontend bitcode and a task-local packet-bounds compiler built at 5a596aad97. Blanket promotion 009b179f8f was not applied. Frontend/compiler hashes, exact commands, object paths, bsame comparisons and replay source identity are in recovery-state.json and /workspaces/kprog-raw/xframe57/baseline-recovery/. The Tetragon replay's 1016 B frame is a new compiler-suffix result, separate from the earlier 728 B object. This replay is not a fresh gen.py production candidate, and establishes no census change.

Compilation times: Tracee baseline replay 96.2 s; Tetragon baseline replay 377.5 s. The completed group-3 and group-5 object suffixes took 5.7 s and 37.0 s. Initial suffix attempts ended at MIR serialization, taking 11.4 s and 26.7 s including transformation; no object or checker verdict resulted. The final newline was corrected and compilation completed, without repeating a checker load. Groups 1, 2 and 4 produce the identical input text and reuse its frame with no suffix compilation. Every group starts from the same measured baseline because no preceding group reduced the frame.

Nine focused cases passed: fixed address, immediate store, matching/differing reaching definitions, unknown entry path, word-register alias overwrite, helper-call overwrite, captured volatile input, and implicit register definition. The initial experiment classified immediate stores as unsupported; its records remain under group-runs-initial and *.initial logs. The completed experiment models STD_imm and analyzes all cells. Both changed objects compiled, and bsame.py reports different executable content versus their respective baseline objects. No production patch was proposed because neither problem gained.

Durable scripts, logs and B: /workspaces/kprog-raw/xframe57/. experiment-sha256.json identifies the exact scripts. group-results.json records frames, timings, executable comparisons and per-group retention decisions. The implementation is group-remat.py; run-groups.py applies each group and measures the object; finish-groups.py records serialization completion. Logs and incomplete measurements remain alongside completed records. Compiler products remain in /var/tmp/kprog-tmp/xframe57/post-{MtIuQx,6yvtCV}/trusted_x86.bpf.{before,packed}.mir and group-*.mir. No timing or performance work occurred.

Exact next step: start a fresh task worktree and derive tag-correlated recipes for the remaining captured-base values, beginning with Tracee group 3 slot 494 and Tetragon group 5 slot 277. Read group-results.json, slot-evidence.jsonl, the retained packed MIR above and /workspaces/kprog-raw/xframe51/post-{MtIuQx,6yvtCV}-provenance.json. The relevant production sites remain normalize_private_stack_accesses in kprog/x86/packet_bounds_ir.cpp and X86_SIM_L_SV_SAVE_ONE/READ_ONE in kprog/verifier_range_shaping.h. The fixed recipe alone leaves whole-cell lifetimes present. A subsequent production candidate needs its worktree's gen.py generation, executable comparison, and a first vindex claim/load/add when the complete rounded chain fits 512 B. Land after a named-pilot acceptance, then generate the still-refused cohort.

The prior xframe54 compilation and xframe56 collector were preserved. They are independent of this task; their status must be checked from their own logs.
