# Counted-copy result collection and instruction evidence

B generated at `28dd46957ace44631d070c3739abecccc08d9f62` (following `ef901cabe79b167a6874822816d58db9c6241189`) has three retained first-load refusals. Collection had completed before this session; this session checked the collected file identities and performed read-only verdict lookups for all four requests. `post-pzCbRM` reuses the context-identical `post-fSeJSO` result. No program was regenerated or loaded in this session.

| Request | Verdict | First stopping instruction | Native P | Processed | Stack bytes |
| --- | --- | --- | --- | ---: | ---: |
| post-3JT6pR | refused: processing limit | B17531 | 0x944 | 16777217 | 488 |
| post-7d0EC6 | refused: processing limit | B17531 | 0x944 | 16777217 | 488 |
| post-fSeJSO | refused: value interval | B40206 | 0x389c | 285390 | 432 |
| post-pzCbRM | retained identical-key refusal | B40206 | 0x389c | 285390 | 432 |

`instruction-evidence.json` binds the mappings to B and native-object hashes. The candidate's three production paths were restored in a temporary task worktree for C rendering. Every neighboring C line used to locate P matched the retained object's BTF line text: 8/8, 8/8 and 9/9. The worktree was saved and dropped; no production change was landed.

At P `0x389c`, the native operation is `strb w9, [x0, w8, uxtw]`. The checker sees the destination base as map `process_call_he`, value size 25632, fixed offset 144, variable offset 0..16383. B40204 adds a second scalar with range 0..16383, reaching offset 32910 including the fixed part. B40206's one-byte store is declined. The interval remains recorded as a refusal.

The native copy at P `0x386c`..`0x3888` initializes w9=0, copies eight bytes at w9, computes w8=w9+8 and w9=w9+16, compares w9 to w25, moves w9=w8, and repeats on unsigned <=. `tail-plan.json` confirms this loop already has an exact counted-region header. For N=max(1,floor(length/8)), both exit induction registers equal 8*N, and the final comparison uses 8*N+8 against length. The generated counted region currently leaves those exit values supplied by its body. The observed tail scalar has the earlier masked-offset bound 16383; this evidence does not establish a concrete out-of-range native execution.

Next step: in a new task worktree restore the retained candidate and express the proven final native induction-register values and comparison operands after the numeric iterator. Preserve ordered loads/stores, flags and all native effects; introduce no runtime rejection or new bound. Check the 0..4095 trip-count and final-state relation plus matcher exclusions. Generate only the still-refused named requests, compare each B with its retained B using bsame.py, then claim and load each different B once. Land only on a named gain. The processing-limit pair needs a histogram for its current B before selecting another transformation; the stopping instruction alone is not a hot-state measurement.

Counts before -> after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6. The coordinator census reference stays arm64 263/349; this task did not refresh the census. The cohort expansion and aframe175 interval groups remain conditional on a named gain and landing. No background job remains for this task.

Existing candidate commits:
- ef901cabe7 — Preserve native copy bounds in exact counted-loop lowering.
- 28dd46957a — Keep discarded-register forms outside counted copy matching.

The indexed verdicts name task arange138; `identity-audit.json` retains the Spark identity and verification-runner hashes. The original source-generation comparison is in `candidate-comparison.json`. Raw collection and indexed logs remain under `/workspaces/kprog-raw/arange138/`; this receipt retains the three compressed checker logs and guest results.

The verification files bundled for these loads match `kprog/verify` at commit `28dd46957ace44631d070c3739abecccc08d9f62`; `verify-source.json` records the source-hash comparison.
