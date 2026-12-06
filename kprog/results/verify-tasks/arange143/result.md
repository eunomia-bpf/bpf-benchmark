Collected all three first-load verdicts at candidate b6dec99792. Every key is refused; no production landing or new generation. post-pzCbRM reuses post-fSeJSO's indexed verdict without a separate load.

Candidate commits retained, unlanded:
- a0206a8943 — Preserve exact counted-copy exit registers and comparison.
- b6dec99792 — Read counted-copy lengths at their native operand width.

Counts before -> after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6. Census reference arm64 263/349 -> 263/349 (no census refresh).

post-7d0EC6's first load had already arrived and was indexed by arange142. The arange142-1 relay response was exit 2, "missing or unknown host line". arange143-1 verified that Spark1's arange142 driver directory was absent. arange143-2 dispatched the two missing first loads under their existing arange142 reservations, with a guard against an existing driver/load log. Spark1 driver PID 2012917 completed both phases. No claim was reacquired and no first load was repeated. Read-only vindex lookups now return exit 0 refused for all four request contexts. All archives, image, checker, verification-driver and result hashes passed the identity audit; loads used verify_guest.py from b6dec99792 (SHA256 5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7).

Instruction evidence, B at b6dec99792:
- post-3JT6pR and post-7d0EC6: refused at B17531 / P0x944 (ldr x8, [x8, #24]), processed 16777217, stack 488 B.
- post-fSeJSO (also post-pzCbRM): refused at B34024 / P0x1680 (ldrb w9, [x2, w8, uxtw]), processed 16777217, stack 432 B; max states per instruction 94, total states 1467888, peak states 9801.
The candidate was reconstructed in a wt.sh worktree to map each current BTF line to P; the exact source line and surrounding source lines match for all three. The reconstruction was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-arange143-20261206T183518Z. No new production delta was made or landed. Source-mapping scratch is /var/tmp/kprog-tmp/arange143/; full generated C is not part of the receipt.

The processing-limit diagnostic permitted by COMMON.md was prepared once for post-fSeJSO at b6dec99792, alongside its retained refusal. Relay request arange143-3.sh starts a 16 GiB guest on Spark1 using the same retained B, source-pinned verification driver, existing kernel/image and standard checker. It captures the checker state stream using agenerr21's recorder; it adds no verdict and changes no indexed result. Relay driver PID/status at receipt: pending. Workspace upload server PID 185917, http://10.42.1.20:19843/, raw output /workspaces/kprog-raw/arange143/. Spark directory /home/yunwei37/kprog-verify/arange143/ contains driver.pid, driver.log, guest.pid and full-state.log.gz. The server exits after one upload and starts analyze.py; expected completion is a few minutes after relay dispatch, depending on guest/capture completion. No session waits for it. First-load upload server 66727 was stopped after all three collections completed; schedule.done tells both first-load drivers to exit.

Exact next step: read spark-relay/res/arange143-3.out and .rc, then /workspaces/kprog-raw/arange143/analysis.log, histogram.json, and diagnostic/identity.json. If no archive arrived, inspect Spark1's driver.log and record its outcome; do not repeat the diagnostic or any first load. Map the histogram's most visited instruction to P using the retained proof and candidate reconstruction, then choose the next semantics-preserving lowering change for that measured location in a fresh wt.sh worktree. Generate only still-refused named requests with a 6 GiB generation limit, compare B with bsame.py, claim and load each changed B once. Land only on a named acceptance gain. The remaining cohort and aframe175 interval groups follow a named gain and landing.

Blocker: all named B remain refused at the processing limit; no acceptance gain permits landing. Diagnostic collection is the only background dependency.
