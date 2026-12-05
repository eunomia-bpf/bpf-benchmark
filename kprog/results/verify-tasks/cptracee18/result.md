Tracee x86 post-3EJcuD: 0/1 -> 0/1 retained acceptances; new B verdict pending.
Candidate b63f20de4f46dff5679303fdd13aba33e2453a56: Preserve proven x86 copy counts across packed register reloads (production, unlanded).
Focused validation: 4095 arithmetic identities, 2 negative matcher cases, 7 context-spill checks, syntax checks passed.
Background PID 212060: /workspaces/kprog-raw/cptracee18/pipeline.sh; generation expected about 20:54Z, guest about 20:57Z (estimates).
Expected outputs: /workspaces/kprog-raw/cptracee18/{gen-active,bsame-active.txt,claim-active.log,load-active,verdict-summary-active.txt,pipeline.exit}.
Exact next step: consume pipeline status and indexed verdict without reloading. If accepted, wt.sh land cptracee18 and record 1/1; otherwise record first refusal instruction and processed count, then wt.sh drop cptracee18. Retained or busy claims stop loading. Update and commit the receipt via csub/commit.sh.
Worktree /var/tmp/kprog-worktrees/kprog-cptracee18 must be landed or dropped within 3 hours of creation. No procedure blocker remains; verdict completion gates landing.
