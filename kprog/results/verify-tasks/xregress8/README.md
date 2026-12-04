# Cilium packet-guard regression repair

Production commit `54a1460a205c2867860ed38dd869ffb4168b78a0` adds eight lines to `kprog/x86/packet_bounds_ir.cpp` and one dated freeze-opening record. It recognizes the generator's exact 64-bit register-only lane-mask assembly as preserving the captured skb state. Existing native head-length guards then reach the ordinary packet-bound lowering. Native P, its branches, the kernel and checker are unchanged.

| Application | Named requests | Before accepted/refused | After accepted/refused |
|---|---:|---|---|
| Cilium | 9 | 0/9 | 9/0 |
| Tracee | 1 | 1/0 | 1/0 |

These are task-cohort counts. Application-wide counts remain the coordinator census. The reference census at `252f7ed982` recorded Cilium 50/64 accepted and the nine losses repaired here. `counts.tsv` keeps the named counts; this receipt performs no application census or timing run.

## Introducing source pair

All nine requests accept with source `b5e2ec6604` and refuse with its immediate successor `73496cd690`. The earlier `30c7d70d36` probe accepts the three entry representatives. `73496cd690` changed byte/halfword lane masks into inline register AND instructions. LLVM reports that side-effecting assembly conservatively as a possible write. `current_headlen` did not recognize its exact register-only template, so a threshold projection between the native skb field reads and their comparison suppressed packet-bound lowering. The standard checker consequently saw a packet read with no established packet extent.

The source-pair builds apply only the local-counter rename from `47aa8cd557`: the integrated historical source otherwise declares `low_words` twice. `snapshot-paths.txt`, `snapshot.py`, `generate-snapshot.sh`, the two build notes and generation records identify these source snapshots. The snapshots restore only task-worktree source. `production-commit.txt` retains the pre-land commit; `landed-commit.txt` records its rebased landed identity. The final restored patch was byte-compared with the patch used to generate the repaired B.

## Per-program verification

The initial view of each refusal was `vlog.py`; `baseline-vlog.tsv` and `refusal-windows.txt` retain the summaries and local register/branch evidence. At the reference census, the three entry families refuse at B281, B534 and B85. At the initial current-master source `546f11a260`, all nine still refuse. The fixed objects accept: post-CevLy1, post-vzC3sD and post-xyJ8dJ process 2218 instructions; post-Hh0ydh, post-T5fkXu and post-ynUTrg process 1958; post-PyuQ7G, post-RfQgIX and post-cMnunJ process 18560. Tracee post-q9evfW, the retained gain of the lane-mask work, stays accepted with 115163 processed instructions.

Every generated object is compared canonically against retained objects with `bsame.py`; comparisons are recorded in the phase result JSON. Atomic `vindex.py claim` authorizes each unseen B/context load, and `add` records every result. The extension of the historical pair to all nine reuses the three already recorded representative verdicts. Across initial master, the earlier probe, both source-pair endpoints and the repaired cohort there are 40 first loads, 40 durable additions and no unresolved claims. `load-counts.json` records those calls. Each changed B is loaded once.

The loads use verification-tool commit `508fd438b146880fc4b7de0b44b8087745cb7257` and verify-b SHA-256 `8451b86df974ec724cf3c7ebcf1d354b4b90aa89002c191351c9dfd218929a96`. `verification-identity.json` binds the source files, binary and retained kernel image. The initial and repaired native proof objects are byte-identical for all nine Cilium requests. `native-proof-comparison.json` records their hashes. `artifact-sha256.json` binds the generated artifacts in `/workspaces/kprog-raw/xregress8/`; `contexts/`, `generation/` and `logs/` preserve the per-program evidence.

## Focused checks and landing

Ten before/after IR cases pass. Byte and halfword register masks permit packet-bound lowering after the repair. A memory-clobber template, a different assembly operation and a real intervening skb write continue to block that lowering. `check-lane-masks.py`, its five LLVM inputs and `ir-checks.json` retain the checks. `git diff --check` passes. The complete production diff is eight added source lines and one dated opening record. The shared packet-bounds binary was rebuilt by `wt.sh land`, master was pushed and the task worktree was removed. The only generator-source difference between generation base `546f11a260` and the landed commit is this eight-line repair.

## Next step

The named regression step is complete. The coordinator can retain the ten acceptances from this receipt when advancing its census; these B need no further load. For the separately listed OTel loss, start from the existing census transitions and its assigned task. There are no task blockers or running generation/load jobs. Raw records remain in `/workspaces/kprog-raw/xregress8/`.
