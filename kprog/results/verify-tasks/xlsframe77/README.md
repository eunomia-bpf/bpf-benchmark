# xlsframe77: numeric full-width spill lifetimes

Production candidates (not landed):
48f5d5b304 Preserve numeric full-width spill values in private payload storage (598 production additions, including the restored discriminator/lifetime candidate).
c3e164cb2d9a66fce1dd67336a5d80f068f5b28f End local numeric spill proofs at calls (1 production line changed).
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused retained, new candidate pending. Application totals remain with the census.
Retained candidate 1b4f1de6d7 was refused at B3 after 4 instructions: frame write at -520. Entry frame 616 B, rounded call chain 672 B. This is entry-frame initialization before translated P; the protected discriminator source is associated with P0x1d1d. No previous B was reloaded.
New lowering: move full-width spill lifetimes into private numeric storage only when every store has a local numeric definition. Preserve 64 bits; retain discriminator and pointer-bearing lifetimes on the frame. Calls and redefinitions end the local numeric proof.
Checks: 10240 discriminator executions, 16384 full-width scalar executions, 3072 mixed-width executions, and 3 call-clobber cases passed.
Background generation PID 769342; pipeline PID 769343; started 2026-12-06T08:45Z, expected finish about 09:15Z. Generation only is limited to 6 GiB and CPUs 8-11. Output /workspaces/kprog-raw/xlsframe77/gen; status /workspaces/kprog-raw/xlsframe77/pipeline-status.json.
The pipeline performs frames -> bsame against xlsframe76 -> claim -> one changed-B load -> index add -> land on acceptance or save/drop on refusal. The candidate is in /var/tmp/kprog-worktrees/kprog-xlsframe77; the pipeline owns its landing or save/drop within the 3-hour lifetime.
Exact next step: after PID 769343 exits, read pipeline-status.json, summary.log with vlog.py, frames.log, and land.log or drop.log. Keep the indexed verdict and do not claim or load the same B again. On refusal map the first instruction to P; if the frame exceeds 512 B, measure remaining full-width scalar components and proof coverage before the next lowering change.
Blocker: the generated candidate has no verdict yet. No landing is claimed.
