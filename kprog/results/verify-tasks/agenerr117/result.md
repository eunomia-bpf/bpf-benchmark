agenerr117: arm64 Tracee processing-limit instruction mapping

Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. arm64 census baseline 261/349 remains recorded at its own source.

The inherited B at 9b12dc6811a4cb67997ea34157272e0c9279b338 remains refused: processing limit after 16777217 instructions, first refusal B21815, frame 360 B. Its existing changed-B comparison, single load and indexed refusal belong to agenerr115; this task performs no new ordinary load, claim, generation or production change. The prior indexed verdict is preserved.

B21815 maps to P0x30f4, ldr x10,[x8], generated C line 41805. It is a 32-bit store from R4 to fp-256 within that load's lowering. All 4327 embedded nonzero C line records match the reconstructed source; 89 line-zero debug records are excluded. The live logical stack offsets at P0x2f5c and P0x30cc..P0x3100 are -264,-256,-248,-80. These values and their tags remain live.

One permitted diagnostic for this B is running on spark1: Python PID 1934072, /home/yunwei37/kprog-verify/agenerr117/diagnose.py. It uses the unchanged indexed B, the recorded kernel and verification binary, log level 6, a 1073741823-byte rotating buffer, and a 16 GiB guest outside the generation memory limit. No diagnostic verdict replaces the indexed refusal. Relay request agenerr117-1 started the process; agenerr117-2 observed it active after 96 seconds.

Expected capture, compression and upload finish around 2026-12-06T12:10Z. Workspace transfer listener PID 161671 remains active on port 46291. Expected archive: /workspaces/kprog-raw/agenerr117/agenerr117-diagnostic-result.tar.gz. Spark logs: /home/yunwei37/kprog-verify/agenerr117/diagnostic.log and guest.log. The worker keeps its full-state log compressed; raw evidence is retained.

Exact next step: after the archive exists, run python3 /workspaces/kprog-raw/agenerr117/collect.py. Read diagnostic-summary.json, identify the most visited native instruction and differing live state fields, and make the next semantics-preserving lowering change in a fresh task worktree restored from the saved candidate chain. Generate only post-xKDiTz, compare with its latest retained B, and load a changed newly reserved B once. Land on a named gain; otherwise keep the refusal and instruction evidence. Stop this transfer listener after successful collection.

The restored task worktree was saved and dropped; no new production candidate was made. No timing or paper work was performed. Blocker for choosing the next lowering change: the state capture is still running. The session ends because only the diagnostic remains outstanding.

Raw evidence: /workspaces/kprog-raw/agenerr117/.
