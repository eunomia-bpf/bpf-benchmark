# Pilot frame measurement and spill cause

The completed Tracee candidate at 009b179f8ff6f905ee3d702bbec685a23356ceff has one function, a measured main frame of 824 B, and a rounded complete call chain of 832 B. It exceeds the 512 B chain limit. Comparison with its retained xframe52 B using coordinator/tools/bsame.py reports different executable relocations. No checker load, verdict claim, new verdict or production landing occurred.

| Application/request | Accepted before -> after | Earlier retained frame / rounded chain | Candidate frame / rounded chain |
| --- | --- | --- | --- |
| Tracee/post-MtIuQx | 0/1 -> 0/1 | 640 B / 640 B | 824 B / 832 B |
| Tetragon/post-6yvtCV | 0/1 -> 0/1 | 728 B / 736 B | Compilation running |

These are named-pilot counts. Cohort sizes remain Tracee 19 and Tetragon 33; whole-application and cohort census counts were not refreshed. Earlier verdicts remain with their original B and source commits.

Frame cause: the completed candidate's pre-frame MIR contains 98 referenced 8-byte spill slots (784 B) in both the before and packed products. The before product has five ordinary objects totaling 35 B; the packed product has three totaling 33 B. All 98 spill objects occur in machine instructions. Their storage alone exceeds 512 B. The previous task's lifetime-aware private-cell eligibility audit recorded 30/30 Tracee and 50/50 Tetragon witnesses eligible; this compilation's measured residual frame is dominated by machine-register spills. The observed main-frame increase from the earlier retained Tracee B is 184 B. measurements.json records executable identity, every function and chain, and MIR object totals; generation.json retains source/compiler identities and elapsed time.

Generation-cost fact: post-MtIuQx completed in 3,620.2 s (60 min 20.2 s). The task prompt names xframe46's earlier 7,200 s generation timeouts. Each duration remains attached to its own attempt; this session performed no repeat generation.

The existing xframe54 worktree remains at /var/tmp/kprog-worktrees/kprog-xframe54 with candidate 009b179f8f (195 additions / 48 deletions including three freeze-open rows; 192 production additions / 48 production deletions). It is unlanded. This session changed no production code. Worktree expiry is approximately 2026-12-05T13:59Z. The running Tetragon compilation is preserved, as requested.

Background launcher PID 770788 and clang PID 770873 started approximately 2026-12-05T11:09:36Z. Raw output /workspaces/kprog-raw/xframe54/candidate-gen/<run>-post-6yvtCV/; progress /workspaces/kprog-raw/xframe54/candidate-generation.log; completion markers /workspaces/kprog-raw/xframe54/candidate-generation.exit and candidate.finished. A 7,200 s reference would place completion near 13:10Z; the process has no completion-time guarantee. /workspaces/kprog-raw/xframe55/processes.txt retains the measured process state. Neither process was interrupted or restarted.

Exact next step: when the Tetragon object exists, run python3 /workspaces/kprog-raw/xframe54/measure.py, which measures both available objects and compares their executable identities with xframe52. Start from /workspaces/kprog-raw/xframe54/candidate-gen/ and /var/tmp/kprog-tmp/xframe54/post-6yvtCV-candidate/. For a different B whose entire rounded chain fits 512 B, construct its recorded request context, use vindex.py claim, load once outside the generation memory limit, and add its verdict. Land xframe54 only with a named-pilot acceptance, then generate the still-refused cohort. If it also exceeds the frame limit, preserve the measurement and save/drop xframe54 with wt.sh before 13:59Z; retain the active compiler until its output exists. A further Tracee frame-reduction task starts from post-MtIuQx-candidate/trusted_x86.bpf.packed.mir and the 98 referenced spill-slot live ranges, rather than repeating the private-cell eligibility audit.

The assigned step ends with the completed pilot's frame cause measured and recorded. Blocking acceptance: the candidate's 832 B rounded frame chain. Tetragon's generation remains a recorded continuation. Verification-source identity is c65d03ba6587a59916d4e33853e8757c12664b10; it was not used for a checker load in this session.
