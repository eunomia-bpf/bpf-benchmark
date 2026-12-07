xsweeprest8: private spill reconstruction and packed-tag frame result

Tracee named cohort: 0/3 -> 0/3 retained accepted. post-MtIuQx, post-NJvQpp and post-cFmuAG each remain 0/1. No production change has landed in this task.

Completed predecessor result: B generated at 64fe9a129d differs from retained xframesweep4 B. Frame choices: 624 B, 536 B and selected 544 B; rounded selected chain 544 B. Saved-tag storage saves 24 B on the selected frame (568 -> 544 B), and 32 B on its rounded call chain (576 -> 544 B). State layout-exceeded; zero index claims and zero checker loads. No checker log exists to summarize. Predecessor worktree was saved and dropped through wt.sh.

Updated frame inventory at 64fe9a129d: 45 pointer representatives (360 B), six 32-bit saved-tag words plus one addressed fault-read word (32 B), eighteen private spills (144 B), one addressed byte; 537 B of objects, 544 B aligned frame. The updated spill identifiers are 714 and 843 where the older inventory had 735 and 841. Full per-instruction records with generated-line and native-instruction mappings are in private-spill-inventory.json.gz; absent debug locations remain absent. Stores and reloads per cell:

| Slot | Stores | Reloads | Mapped native sources |
| --- | --- | --- | --- |
| 662 | 121 | 97 | 24 |
| 681 | 1 | 6 | 3 |
| 682 | 2 | 42 | 0 |
| 683 | 90 | 206 | 93 |
| 694 | 40 | 89 | 54 |
| 701 | 50 | 78 | 13 |
| 702 | 175 | 190 | 77 |
| 703 | 73 | 174 | 61 |
| 704 | 13 | 76 | 27 |
| 705 | 35 | 95 | 54 |
| 706 | 42 | 27 | 55 |
| 708 | 60 | 102 | 58 |
| 709 | 71 | 16 | 40 |
| 710 | 56 | 147 | 23 |
| 711 | 61 | 14 | 9 |
| 712 | 44 | 143 | 27 |
| 714 | 7 | 9 | 5 |
| 843 | 1 | 2 | 0 |

Candidate 906ebb3f08c99031cfd87e6079ad42990fd9b5b6, Reconstruct private word identities from unchanged frame roots: retains predecessor zero-extension, disjoint pointer lifetime reuse and eight-nibble saved-tag packing; recognizes zero-extended word root loads and zero-extending private word identities when reconstructing values from unchanged roots. Full-width identities retain upper bits. Native accesses, flags and access order remain represented. Eleven focused tests pass. A diagnostic application of the extended lifetime reconstruction to the already packed 64fe9a129d MIR found zero additional reconstruction plans; generation from the changed source is the pending measurement.

Background pipeline PID 1978468, started 2026-12-07 about 20:15 UTC; expected generation completion 20:29-20:34 UTC, then conditional first load when the rounded call chain fits. Pipeline /workspaces/kprog-raw/xsweeprest8/pipeline.sh; log /workspaces/kprog-raw/xsweeprest8/pipeline.log. Worktree /var/tmp/kprog-worktrees/kprog-xsweeprest8, created about 20:11 UTC; three-hour TTL deadline about 23:11 UTC. Generation uses one process on CPUs 8-19 under 6 GB; guest loads are outside that limit. Compiler intermediates remain under /var/tmp/kprog-tmp/xsweeprest7/retained-intermediates for source mapping and /var/tmp/kprog-tmp/xsweeprest8/retained-intermediates for the new generation. Raw data and logs remain on /workspaces.

Exact next step: read /workspaces/kprog-raw/xsweeprest8/candidate-result.json once pipeline PID 1978468 ends. finish.py compares against the most recent B at 64fe9a129d using bsame.py's printed word, records over-limit frames without claiming/loading, and stops on same, retained or busy. A changed fitting B is claimed once and loaded once; record its P mapping, processed count and vlog.py summary. On acceptance generate only post-NJvQpp and post-cFmuAG still lacking acceptance, compare each with its latest retained B, claim changed fitting B and load each once, then land xsweeprest8 when named requests gain. If the chain remains over 512 B, retain its frame choices and inspect the remaining high-reload spill roots (683:206, 702:190, 703:174, 710:147, 712:143 reloads at 64fe9a129d); preserve native memory-read results and reconstruct only from proven unchanged roots. Save/drop any candidate without gain and remove compiler intermediates after evidence extraction; land or save/drop before the worktree TTL.

Blocker: candidate generation and frame measurement are running. This session ends with the durable handoff; no timing or paper work was performed.
