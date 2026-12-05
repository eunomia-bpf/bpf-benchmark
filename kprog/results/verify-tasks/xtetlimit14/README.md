# Fixed-width stack fill result

Application: x86 Tetragon; fourteen named requests sharing post-13aOPX B. Before: 0 accepted / 14 refused. After: 0 accepted / 14 refused. No application census ran.

The xtetlimit13 pipeline exited 0. Candidate 3bceb6ada3e87ccdd03b85333ccf493f74c8a31c generated a different B from the retained xtetlimit11 B. Its newly reserved first stock-checker load was indexed refused: B63798, 16,777,217 processed instructions against a 16,777,216 limit, 496-byte frame, 512-byte rounded chain frame. add.json preserves the index acknowledgement. This session performed zero generation and zero ordinary verdict loads.

B63798 maps to P 0x22d0, lea edi,[r10+0x14]. instruction-evidence.txt keeps the final twenty-one checker lines; source-mapping.json keeps the BTF source mapping. This identifies the stopping instruction. The per-instruction visit capture measures repeated states separately.

The candidate gained no acceptance. wt.sh drop xtetlimit13 saved its commits and removed its worktree at 2026-12-05T19:03:34Z. Saved directory: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit13-20261205T190334Z. Candidate commits remain 3bceb6ada3 and 4b1d5b5720; no production change landed.

A single state-visit diagnostic completed for this B under /workspaces/kprog-raw/xtetlimit14/diagnostic, PID 116725. The first launcher stopped before a B load because /var/tmp was absent in the guest; guest-path-error.log records that error. The corrected launcher uses the shared verify_guest.py, whose SHA256 matches the candidate worktree. Its capture is diagnostic and adds no acceptance. The run script analyzes the completed full-state.log and compresses it after analysis. capture-run.sh, capture-state_log.c and capture-analyze.py preserve the diagnostic inputs.

Source commit and verifier source are pinned in source.json. programs.tsv preserves the fourteen-request manifest from xtetlimit2 with its original verdict provenance. Next step and running-job details are in result.md.

The completed diagnostic exited 0 and analysis exited 0 at 2026-12-05T19:05:03Z. Its rotating-buffer record contains 638,623 instruction visits and 1,167 distinct instructions. B63779 through B63792 in the twelve-row histogram each occur 3,167 times. B63779 maps to P 0x22b4, or r8d,ecx; subsequent rows cover flag computation, P 0x22be zero-extension, and P 0x22c2 stack storage. Samples include R3=0 and nonzero 32-bit scalar states with distinct identities, plus R1/R4 pairs 0/0, 1/0 and 1/1 at B63780. The counts describe the retained buffer, not all 16,777,217 processed instructions.

diagnostic-histogram.json preserves the measured rows and sample states. The 1,073,741,823-byte capture was compressed to /workspaces/kprog-raw/xtetlimit14/diagnostic/full-state.log.gz. The measurement step is complete; the next lowering change starts from this scalar OR / flag block.
