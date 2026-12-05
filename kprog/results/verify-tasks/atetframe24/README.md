# Arm64 Tetragon frame reduction

Tetragon retained acceptance: 0/16 before, 0/16 after. Zero claims, zero loads and zero new checker verdicts. The remaining fourteen requests await a representative gain on landed source.

## Measured packed candidate

31572f42acf14e4bb99574c563dac3fbb44bc59d generated post-BZEDvA and post-JJoagQ with matching start/end source identities and empty source diffs. Each frame is 680 B, rounded to 704 B, with zero subprogram calls, reduced from 856 B (rounded 864 B). Each object differs from both its atetframe22 predecessor and atetframe20 baseline according to bsame.py. The frames remain above 512 B; neither object was loaded. These are static frame measurements.

Direct stack liveness peaks at 644 B at B138986 for post-BZEDvA and 640 B at B179530 for post-JJoagQ. The dataflow equations were checked at 498138 and 496200 instructions. packed-spill-groups.json names the largest three root groups and representative reaching stores. post-BZEDvA root -144 occupies seven destination slots (example B11131); root -184 occupies six (B6476); root -256 occupies six (B30798). post-JJoagQ roots -184, -144 and -208 each occupy seven slots. Full reports remain in /workspaces/kprog-raw/atetframe24/candidate23-analysis/.

The earlier worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe23-20261205T154430Z. Its measured packing reduction is carried as b5c33d8399f33066ef2cafbfe36ef455018c5ce7 in this task worktree.

## Current candidate

210bee183de2ac41c093ef33e4529aff34c422a7 adds recompute_frame_values to arm64 frame allocation before existing private-cell reuse. A forward control-flow analysis tracks full-width direct frame copies and signed-32-bit constant offsets. It removes one largest eligible root group and regenerates each read from the unchanged root. Root writes invalidate dependent values; joins retain only identical relations on every incoming edge. Indirect or partial frame accesses exclude that cell. Calls discard register relations. The transformation preserves source operations and ordinary static pointer values.

Production change: 114 Python lines plus one freeze evidence row; carried packing: 5 header insertions and 11 deletions plus one evidence row. Five focused checks passed: affine recomputation, intervening root write, indirect root access, call register clobber and branch root mutation. Python syntax and git diff checks passed; hooks passed. Candidate generation and its frame effect remain pending. Neither candidate is landed.

Generation shell PID 1034917, processes at 2026-12-05T15:56:18.469065+00:00: ['1034917       1 Ss         01:23 bash /workspaces/kprog-raw/atetframe24/generate.sh', '1034919 1034917 Sl         01:23 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetframe5/requests.tsv /workspaces/kprog-raw/atetframe24/candidate/gen /var/tmp/kprog-tmp/atetframe24/candidate 2']. Expected completion approximately 2026-12-05T16:05:18.469065+00:00, estimated from the prior 438-second pair. Status: /workspaces/kprog-raw/atetframe24/candidate.rc; log: /workspaces/kprog-raw/atetframe24/generate.log; generated objects: /workspaces/kprog-raw/atetframe24/candidate/gen/REQUEST/trusted_arm64.bpf.o. Only generation has the 6 GB address-space limit; two workers use CPUs 8-19. This receipt hands off under the no-wait rule.
