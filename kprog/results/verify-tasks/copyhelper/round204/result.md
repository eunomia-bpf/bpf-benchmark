Copyhelper204: independent destination dispatch in strided qword copies

The copyhelper203 pipeline exited 0. B at 52ed25e28d was refused for post-fg2gAp at B48790 / native P0x4758, mov QWORD PTR [rdi+rax*1],rsi, after 113,742 processed instructions. The checker reported a 432-byte stack; the object entry frame is 496 bytes. post-vGBOlO reused that indexed refusal with zero additional loads. Both objects differed from the copyhelper202 objects under the executable-object comparison. The prior verdict remains: B at 975f1a1a71 refused at B9482 / P0x10b7 after 2,790,283 processed instructions, entry frame 496 bytes.

Instruction evidence: the ELF line table maps B48790 to generated C58554, and reconstruction of the specializer output, including affine-range and register-read declarations, maps C58554 to P0x4758. The checker types R3 as a process_call_heap map-value address and refuses arithmetic right shift by three. The store's general memory-domain lowering reaches private-stack metadata arithmetic when the source and destination do not both select the existing direct copy arm. The original source and destination have independent domains.

Production commits in /var/tmp/kprog-worktrees/kprog-copyhelper204:
- 993f7cfd24 — Preserve saved address bases and comparison operands. Carries predecessor 52ed25e28d onto master 0c05d7d5ad: 4,201 insertions and 55 deletions, including four freeze-record rows.
- 6e63a819319dcadce8207ae0acb72531c1f9068b — Factor independent map-value arms in strided qword copies. Reuses the ordered qword pair lowering inside the general iterator path, selecting source and destination map-value arms independently. The original decoded operations handle the other domains. Production delta: 11 insertions and 2 deletions, plus one freeze-record row. Native addresses, widths, order, index and final loop state remain intact.

Validation passed: 108 native cases covering six source domains, six destination domains and three overlapping-copy displacements; all retain the ordered LSLSLS trace and expected bytes. The generated P0x4758 path has independent source/destination map-value arms and decoded fallbacks. Python syntax and git diff --check pass. The predecessor worktree was saved and removed after its candidate was carried forward; its logs and evidence remain.

Pipeline PID 1288551 started near 2026-12-07T07:23Z. Expected finish near 07:29Z, using approximately 114 seconds per generation plus a first load. Generation alone is limited to 6 GiB. The pipeline generates both named requests, compares each with copyhelper203, checks the shared verdict index and loads each newly reserved changed B once. Identical objects and retained or busy index entries stop before loading. Guest loads run outside the generation memory limit. Candidate and verification source: 6e63a819319dcadce8207ae0acb72531c1f9068b. No candidate verdict or landing is claimed here.

Outputs: /workspaces/kprog-raw/copyhelper204/{pipeline.log,pipeline.exit,generation.exit,gen/,loads/}. The load directory will contain load-decisions-post-*.json and loads-post-*.results.json. The driver and current parent PID are retained in the same raw directory.

Counts before -> recorded after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8.

Exact next step: after PID 1288551 exits, read pipeline.exit, both load-decision files and any load results once. Summarize the first new checker log with coordinator/tools/vlog.py. On a named gain with frames at most 512 bytes, land copyhelper204 with wt.sh land and commit its verdict receipt. On refusal, map its first instruction to P and record the processed count next to B48790 / 113,742 and B9482 / 2,790,283. Finish only an incomplete generation or load step, retaining any existing claim. Do not repeat completed generation, claim or load steps. Save/drop this worktree if the candidate has no named gain; otherwise land it, before 2026-12-07T10:00Z.

Blockers: none recorded. The session ends while the pipeline runs, under the no-wait rule.
