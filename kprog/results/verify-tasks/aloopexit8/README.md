# Narrow arm64 stack scalar candidate: fresh load step

Source base: e32478ccfc636407a288294ed0fb049185f32852.
Verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
The worktree applied the inherited candidate7.patch, 33 added and 2 removed
production lines in arm64_sim_local_bpf.h. Its design basis is design.md
pipeline step 2: specialize the faithful interpreter to P to obtain B for
ordinary stock-verifier checking. The candidate remains unlanded.

| Application scope | Before accepted | Fresh after accepted | Retained scope |
| --- | ---: | ---: | --- |
| Tetragon loaded requests | 0/2 | 0/2 | post-5sOQk2, post-BvRFVA |
| Tetragon named requests | 1/15 | 0/2 loaded; 13 pending | accepted post-EeZd6b retained |
| Tetragon whole application | census-owned | census-owned | no census run |

Each of post-5sOQk2 and post-BvRFVA generated a fresh B and was loaded once
in one arm64 KVM guest on Spark2 (spark-d5fe). Generation reached object
emission with the landed basic-block label option; post-5sOQk2 completed
in 264.0 seconds. Both loads were refused at B6501, with 7,153 processed
instructions and stack depth 368. The exact refusal is: math between
map_value pointer and 4294967168 is not allowed. The guest completed with
ALOOPEXIT_GUEST_STATUS:0 and powered off. spark-identity.json records the
kernel image, native-link and verification-script hashes.

B6496 loads R2=0xffffff80 from fp-320. B6497 follows the w5=6 path;
B6501 adds R2 to R6, a buffer_heap_map map-value pointer with value size
4352 and offset 4096. DWARF maps B6501 to generated source line 2359,
P 0xaf8: adds x2,x23,x19. P 0x9f8 computes subs w8,w24,#0x7f and
P 0xa04 selects w19 with csel w19,wzr,w8,lo. These are the next arithmetic
and condition-code sites to trace. This step establishes the refusing
path; whether the cause is in P or its translation remains open.

The two native input objects have identical SHA-256 values, as do their
metadata files; their independently generated B object digests are both
recorded in first-input-identity.json. Logs were first summarized with
vlog.py, followed by the short register/branch and disassembly slices here.
The earlier retained loads stop at B10693 with 16,777,217 processed
instructions; the accepted post-EeZd6b control remains retained at
3,538,959. No retained B was loaded again.

This session ends after the fresh-candidate load and diagnosis step.
The remaining 12 target loads and fresh post-EeZd6b control load are pending.
Two in-progress generations (post-HijY2g, post-PsCMSM) and the queued
requests were stopped at this boundary; they produced no new load.
The task-owned generation process group and pack waiter were ended.
Inherited idle pack/server PIDs 1236208 and 1236209 were also ended after
checking their command lines. Raw inputs, new B, complete logs and load
scripts remain under /workspaces/kprog-raw/aloopexit8/.

Production commits: none. The candidate has no accepted gain in the two
newly loaded requests. wt.sh drop aloopexit8 saves the task worktree patch;
the receipt is committed separately through the shared-tree receipt helper.

Next: inspect post-5sOQk2-refusal.txt, post-5sOQk2-B6501.txt,
post-5sOQk2-source.txt and the raw post-5sOQk2-P-disassembly.txt. Trace
P 0x9f8/0xa04/0xaf8 and the simulator's ADDS_REG/CSEL semantics to explain
R2=0xffffff80 and the retained map-value tag before changing the generator.
Begin a new task worktree at master and reapply candidate.patch if needed.
Generate new B after a change, then complete the 14 targets and control;
land only after accepted gain with no accepted loss. post-Z9ztjU remains
its separate copy-loop task.
