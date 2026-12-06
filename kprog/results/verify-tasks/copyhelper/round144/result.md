copyhelper144 — private-word SSA promotion candidate

Production candidate: 48977f26ce Preserve private-word comparison values through proved unchanged reloads (unlanded). Restores the saved chain 1d5d379e1e through 91fb3cb774 on master 0db09630f1 and adds all-path comparison-to-reload SSA reuse. Production changes follow the faithful interpreter specialization sentence in kprog/docs/design.md. Native P and the standard checker remain unchanged.

Previous pipeline: copyhelper143 pipeline.exit=0 and generation.exit=0. post-vGBOlO matched the indexed refused B of post-fg2gAp; no additional load occurred. vlog.py summarizes its existing log: refused, first refusal B580176/P0x4792, processed 256,767, stack 512 B. The map-backed full-width P0x478d reload lost the earlier comparison interval. Earlier verdicts remain with their objects and commits.

Implementation: capture the value already read by each proved full-width private-word CMP and reuse that value in the helper-size reload. Every incoming path must cross a matching scalar comparison, and each comparison must follow a full-word initializing store. The proof rejects calls, SP writes, cycles, external entries, released stack locations, unresolved aliases and overlapping writes. All six comparison flags remain as before. The three proved reloads are P0x4406, P0x45de and P0x478d; six comparisons provide their SSA values.

Validation: all 88 scalar proof nodes close, zero pending. Existing tagged-spill, scalar-read-recovery, entry-tag, tagged-store, unresolved-helper and external-entry counterexamples pass. New full/partial overlap, unknown alias, call, SP-change, external-entry and missing-initialization counterexamples retain memory reloads. Python syntax checks and pipeline shell syntax checks pass.

Counts before -> after (inherited; no census or new verdict yet): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8.

Running: pipeline PID 66438, generation supervisor PID 66439, started about 2026-12-06T14:10Z. One generation worker on CPUs 12-15 under a 6 GiB virtual-memory limit. Both named requests generate serially. Expected generation completion about 14:41Z from the predecessor's 908-second per-request duration, followed by comparisons and any permitted first load. Guest loads run outside the generation limit on CPUs 8-11. The task worktree is /var/tmp/kprog-worktrees/kprog-copyhelper144; deadline about 17:06Z. It remains for the running generation; the candidate commit is durable in the shared object store.

Outputs: /workspaces/kprog-raw/copyhelper144/pipeline.log, generation.exit, pipeline.exit, gen/*/gen.json, loads/*.bsame.txt, loads/*.frames.json, loads/load-decisions-post-fg2gAp.json and first-load results/logs. The pipeline checks clean matching generation identities, compares each B against the most recent retained B, and stops at same/retained/busy verdict-index outcomes. A newly reserved key permits one ordinary load. Cross-request matches reuse the resulting indexed verdict. Frames over 512 B are recorded without launching a load.

Exact next step: after pipeline.exit appears, inspect both generation identities and decisions. Summarize each actual new checker log with vlog.py; do not reload retained objects. On a named gain, refresh freeze-open evidence and land copyhelper144 with wt.sh land. Otherwise retain the measured first refusal or frame evidence, save/drop the worktree with wt.sh drop, and identify the next change from that instruction. Commit final verdicts/receipts and remove only completed compiler scratch under /var/tmp/kprog-tmp/copyhelper144. No repeated loads or performance work.

Blocker: generation and the dependent comparisons/first loads are running. No candidate has landed and no new acceptance is claimed.
