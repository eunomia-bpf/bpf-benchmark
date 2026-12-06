aframe149: map the retained Tracee processing-limit instruction

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
The aframe148 completed-verdict receipt already exists at 35f09f330e.
Retained B at 0c6acf17dbe1f158b5fbe2d86ce688d779928c19 remains refused:
16,777,217 processed instructions; 440-byte stack; last instruction B8043.

B8043 maps through the retained BTF line record at B8041, source line 12580,
to P0xf08: tbz x8, #63, f18 <vfs_writev_magic_return+0xf18>.
The reconstructed source matches that exact retained source line.

One diagnostic capture of this retained B is running on spark1, driver PID
1847889, under /home/yunwei37/kprog-verify/aframe149-diagnostic.
It uses the agenerr21 state-log capture path, fresh destination and port 19949,
the aframe148 retained input archive with executable modes preserved, and a
16 GiB guest outside the generation-only memory cap. It adds no ordinary load
or new verdict. Local upload server PID 523001 receives the expected archive:
/workspaces/kprog-raw/aframe149/aframe149-diagnostic-result.tar.gz.
Estimated completion: 2026-12-06T05:25:00Z. Relay status request aframe149-2
records the guest PID and driver status when it returns.

Tracee named cohort before: 0 accepted / 1 refused.
Tracee named cohort after: 0 accepted / 1 refused.
Other applications: zero generations and zero loads; totals stay with census.
No new production commit. The prior candidate was restored in one task
worktree, then saved and dropped at 05:16Z without generating another B:
/workspaces/kprog-raw/worktrees-saved/kprog-aframe149-20261206T051606Z.

Exact next step: when the archive exists, run analyze.py then map_hot.py from
/workspaces/kprog-raw/aframe149/. The rendered compiler intermediate used by
map_hot.py is /var/tmp/kprog-tmp/aframe149/post-TNNfTY.c. Histogram state visits,
map the hottest ranges to P, and inspect the sampled differing register and
frame values. Restore the candidate in a new wt.sh task worktree only for the
measured lowering change. Generate under 6 GiB; compare with bsame.py; claim
and load each different B once; land on named-request gain or record refusal.
The saved scripts map_source.py and map_stop.py reconstruct the source mapping
if the intermediate is lost. No timing or paper work was performed.
