# Continuation

Snapshot 2026-12-04T05:42:48.150419+00:00. Source `0a8a2de82dd8a611dbafece6fdddde0a53c17592`, task worktree `/var/tmp/kprog-worktrees/kprog-xframetr`.
Current named Tracee outcomes: 5 accepted, 7 refused, 15 pending generation, 0 deferred claims. Production has no edits.

- generation: PID 3579956; Ss         25:56 bash /workspaces/kprog-raw/xframetr/generate.sh
- observe: PID 3590399; Ss         20:19 python3 -u /workspaces/kprog-raw/xframetr/observe.py
- guest: PID 3622563; S          00:07 /opt/virtme-ng/bin/python3 /usr/local/bin/vng --run /workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage --cpus 2 --memory 4G --user root --rwdir /workspaces/kprog-raw/xframetr/verdicts-20261204T054240Z --exec mount -t debugfs none /sys/kernel/debug; insmod /workspaces/.agent-state/kprog-ck/verified-module/bpf_x86_native_lab.ko; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/xframetr/load-20261204T054240Z.tsv /workspaces/kprog-raw/xframetr/gen /workspaces/kprog-raw/xframetr/verdicts-20261204T054240Z 2 /workspaces/kprog-raw/xframetr/verdicts-20261204T054240Z/inner

Generation estimate: 06:20-06:50 UTC on 2026-12-04, based on observed 3-worker completion times; first-load observations follow each completion. Read `generation.log`, `progress.json`, `observe.log`, then rerun `python3 /workspaces/kprog-raw/xframetr/report.py` to refresh this snapshot. Reuse completed decisions and never rerun their B loads.

Exact next step: finish the pinned current-master generation/comparison/first-load pass for all 28 rows of `requests.tsv`. Resolve any deferred key by lookup after its owner finishes. If a claim is left without a verdict, reconcile that attempt's guest log before taking another action.

After that pass, reuse the existing xframe lifetime fix rather than create a second implementation. Start from `lifetime-owner.json`, `/workspaces/kprog-raw/xframe23/lifetimes24-source.json` and `/workspaces/kprog-raw/xframe23/lifetimes24.patch`. The active owner is `/var/tmp/kprog-worktrees/kprog-xframe`; preserve its uncommitted header and running generation. The change removes zero initialization and invalidation stores for named auxiliary representatives while preserving typed volatile save/load pairs and the generic fallback. Check its current landing status first.

The relevant source is `kprog/verifier_range_shaping.h`: `X86_SIM_L_SV_DECLARE`, `X86_SIM_L_SV_CLEAR_ONE` and the guard in `X86_SIM_L_SV_READ_ONE`, together with the binding in `kprog/x86/x86_sim_inline.h`. `lifetime-check.log` records the independent host semantic cases against the corresponding named-cell macro definitions.
Start the changed-source pilot with post-0Zd0KG and post-AkiUJ2: their current B first refuses at B142803, a constant 16384 spill to R10-528 after 8783 processed instructions. post-7vL5se first refuses at B1, R10-568. Regenerate through the worktree's `kprog/verify/gen.py`, compare against this pass's retained B and load only a new B once through claim/add. Extend to every named request and other changed B before landing a gain. Keep accepted post-DEtKbV's current B verdict. post-4ZLWnI has moved to a different problem: B193735 dereferences ctx(off=80), stack 472.

This task has not applied a production candidate. The existing owner is implementing the same fix; this task keeps its named-request evidence and host semantic check for that continuation. The worktree is retained for running generation and remains subject to its three-hour TTL.
