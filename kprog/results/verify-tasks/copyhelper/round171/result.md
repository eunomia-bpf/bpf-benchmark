Halfword scalar endpoint lowering, copyhelper171, 2026-12-06

Counts before -> after so far: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. These are retained task-cohort counts; no application census ran. The new candidate has no verdict yet.

Collected the completed copyhelper170 pipeline without repeating generation, claims or loads. B generated at dfa4bcc2984829f97aa1ad44f43bd919fa478ca2 was refused for post-fg2gAp after 11,118,948 processed instructions, frame 488 B, first refusal B14895. post-vGBOlO reused that indexed refusal without another load. vlog.py output is retained in predecessor-vlog.txt. Both previous and new verdicts remain attached to their own B and source commits.

Measured cause: B14891 masks the captured remaining value to 0..1; B14892 reloads the typed map base, B14893 subtracts the scalar from the pointer, B14894 adds 4094, and B14895 reads the halfword. The intermediate pointer has signed variable offset -1..0; the checker reports unbounded memory access. BTF maps the expression to the halfword source endpoint emitted for native P0x1238. The finite all-path proof records source starts 4093 and 4094 with both bytes inside the certified interval. predecessor-evidence.json preserves the bounded instruction excerpt, BTF lines, log path and object identity.

Production commits in /var/tmp/kprog-worktrees/kprog-copyhelper171:
- 2ffd77f730: Preserve the correlated source endpoint through native qword copies. Restores 75e6a10d2d onto current master; 3,770 added / 69 removed production and freeze-record lines.
- de602c6966: Preserve the halfword residual source address through lowering. Restores dfa4bcc298; 34 added / 7 removed production and freeze-record lines.
- 38a2463086b86dc127c44887194ddd551879cb63: Keep the halfword endpoint scalar before typed base addition. 8 added / 1 removed production and freeze-record lines.

The new lowering finishes 4094-(captured remaining & 1) as a scalar before typed base addition. An empty register constraint retains that evaluation boundary through LLVM. It emits no instruction or runtime condition, and preserves the exact modular address, read width, flags, destination writes and fallback behavior. The change follows the faithful interpreter sentence in kprog/docs/design.md, quoted in its commit message.

Checks pass: 2,048 halfword tails, starts 4093/4094, 24,576 modular byte cases, 12 negative mutations; eleven predecessor checks, including 1,047,040 native induction iterations and 12,288 byte endpoint cases. Python compilation and git diff --check pass. check.log, focused.json and halfword-checks.json retain the results.

The predecessor worktree was saved and removed after its pipeline completed: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper170-20261206T223813Z. The committed chain is restored in this task worktree.

New pipeline started 2026-12-06T22:37:42Z, PID 518094. Expected finish approximately 22:45Z, dependent on checker completion. It generates only post-fg2gAp and post-vGBOlO with candidate 38a2463086 and its verification source, one process on CPUs 8-19 under 6 GB. Each B is compared with its retained dfa4bcc298 B using bsame.py; unchanged or indexed B keeps its verdict, and only a newly reserved B loads once. Guest loads run outside the generation memory limit. No production change has landed.

Outputs: /workspaces/kprog-raw/copyhelper171/pipeline.log, generation.exit, pipeline.exit, gen/<request>/gen.json and trusted_x86.bpf.o, loads/load-decisions-<request>.json, loads/loads-<request>/*.json and *.log.gz. Drivers: run.sh, load.py and analyze.py in that raw directory. Generation products: /var/tmp/kprog-tmp/copyhelper171/generation; gen.py removes per-request scratch.

Exact next step: collect pipeline.exit and both load decisions without repeating jobs. Run python3 /workspaces/kprog-raw/copyhelper171/analyze.py < /dev/null; it invokes vlog.py and writes bounded instruction evidence. If either named request gains with a frame at most 512 B, land copyhelper171 with coordinator/wt.sh land and record landed source identities. If both remain refused, map the first refusal through BTF, save/drop the worktree, and record the measured next lowering obligation. Preserve all verdicts. Update this receipt and the coordinator result.md with final counts and background process state.

Task worktree created about 22:34Z; land or save/drop before its 3-hour TTL (reaper at 165 minutes). There is no known external blocker. At this handoff the generation/load pipeline is active; no additional independent step remains in this session.
