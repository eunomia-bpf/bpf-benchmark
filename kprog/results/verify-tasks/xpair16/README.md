# Tracee native map-copy extent, xpair16 continued by xpair17

The saved lowering chain `4dc9aadfd5` was restored on the task base as candidate `c5151f69a7747270a332ede4c732348e29078d1b`. All four production files match the saved chain exactly. The design basis is the faithful interpreter described in `kprog/docs/design.md`: acceptance certifies the interpreter running P throughout. No new bound or map layout was introduced.

`post-8wjan3` generated in 85.6 seconds. `bsame.py` reported identical executable content to the retained B at `4dc9aadfd5` (key `30b314a799c7cc997bf3fda21ff83d0188bac77f942ae5a7bbf505a9a5f22d1e`). Its refused verdict is retained: B112438 / native P0x2204, 29,290 processed, frame 384 B. There was no claim or load for the identical B. Verification component identity is recorded in `verification-identity.json`.

Native pointer predecessors at P0x2204 are P0x1fd7 (map base + 152), P0x1fea (argument pointer loaded from that location), and P0x20ca (native stack temporary). The map-base storage comes from task_info_map lookups at P0x22e and P0x10e6. Native EBP comes from the size table at P0x1fed or the 16/28/110 assignments reaching P0x2139. The taken affine edge at P0x1ffe preserves 1..110. Destination-buffer bounds do not constrain the remaining map source extent.

The recorded map value has 200 bytes and the direct source starts at 152, leaving 48 bytes. Type 14 is CRED_T. The native table entry is 88; its pointer-mask bit and value-mask bit are clear, so this case retains the direct map-value address, reaches the affine edge, and takes the word-copy loop. Static arithmetic of the unchanged loop gives offsets 0,8,16,24,32,40,48,56,64,72,80. At P0x2190, offset 48 reads map bytes 200..207. This is a native extent violation on the decoded CRED_T path; imposing length 48 would change P.

The precise byte-site distinction is retained: length 88 is even, so the CRED_T path skips P0x2204. The checker's final-byte refusal is a conservative state at that site; it does not establish native byte-site reachability for CRED_T. The native word-copy extent independently prevents a faithful universally safe lowering for this decoded case. This task does not execute an out-of-range native access or establish that an application configuration supplies CRED_T at this argument. Instruction excerpts, source excerpts, table values, and each predecessor are retained in the evidence.

| Scope | Before | After |
| --- | --- | --- |
| Tracee named cohort | 0/2 | 0/2 |
| post-8wjan3 | 0/1 | 0/1 |
| Supplied x86 census | 299/385 | 299/385 |

No census ran. The candidate was saved and its worktree removed; no production change landed. Raw outputs remain under `/workspaces/kprog-raw/xpair16/`. Compiler scratch was removed after preserving compiler records. There are no running jobs or pending claims. The session completes the native extent classification; `result.md` records the next step.
