# Private representative binding outcome

Recorded 2026-12-05T06:08:09.064700+00:00.

Continues xframe46 receipt 54bcb66471 and retains its per-program verdicts.
Candidate 4d707a10933b915f1ee9931fe8cfb49136fe3068: ordinary pointer binding after tagged lifetimes with wide-first storage allocation (dfe478ba87af15122c780f8fbeb889870b9b23b5).
Design sentence: specialize the faithful ISA interpreter and submit the generated program to the standard checker.

The previous first-stage B matched retained B: Tracee post-MtIuQx 648 B; Tetragon post-6yvtCV 728 B. Both had zero retained acceptances before the promoted generation.
Validation retained from xframe46: 32 storage-reuse paths and 16 definition-web paths; 800,000 macro reads matched digest dfaf9d6fb63fbef5.

Promoted per-program results (see pilots.tsv):
- post-MtIuQx | tracee | 648 | pending | pending | pending | 0 | not-loaded
- post-6yvtCV | tetragon | 728 | pending | pending | pending | 0 | not-loaded

Scoped accepted pilot counts: Tracee 0/1 -> 0/1; Tetragon 0/1 -> 0/1.
The count covers these two pilots only. Other requests retain their recorded verdicts.
Landing status: Unlanded; promoted generation continues in the xframe46 worktree..
Frame-gated continuation completed: False.
Raw generation and load records: /workspaces/kprog-raw/xframe46/.
Compiler products: /var/tmp/kprog-tmp/xframe46-promoted/.

Background jobs: generation continuation PID 29164; frame-gated load watcher PID 58908. The prior 2026-12-05T06:03Z finish estimate has elapsed. Expected finish is currently unknown; the next status checkpoint is 2026-12-05T06:20Z.
Exact next step: preserve /var/tmp/kprog-worktrees/kprog-xframe46, check continue.done and xframe47-load.log, then inspect per-pilot frame-gated decisions. Land xframe46 on a named-request gain; otherwise drop xframe46 and record the frame cause.
