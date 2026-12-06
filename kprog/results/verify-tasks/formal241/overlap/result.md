Concurrent launch receipt, formal241, 2026-12-06T20:54Z.
Two launch roots for the same task were observed: 348969 and 350353. This receipt is from the overlapping launch; the other launch continues the task.
Committed proof migrations observed: de42dcae8d Align data tag-loop proof with exported scalar temporaries; 4bf98a236c Align halfword fault-run proof with exported source body. Neither commit was created by this overlapping launch. Its attempted source updates equal the committed files; production and proof lines contributed here: 0.
Focused builds passed: ConfigByteDataTagLoop (PID 351703), ConfigHalfFaultRun (PID 352776), and half-migrated stage (PID 353279). The half-migrated stage duplicated the already completed focused build; all logs remain recorded.
Dependent build PID 353598 exited 1. First failing obligation: kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteDataSelect.lean:112:2.
The concurrent launch subsequently passed the selector focused build (PID 353493). Its half-input focused build reached kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigHalfFaultInput.lean:39:2.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Scoped O1/O2/O4: 4/1/1 -> 4/1/1.
Exact next step: the continuing launch migrates ConfigHalfFaultInput.lean:39:2 and downstream obligations, then rebuilds MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite and runs make check once. No full make check was launched by this overlapping session.
Blocker for this launch: another active launch owns this same task and proof paths. This launch ends without further edits; no background job started by this launch remains running.
Raw evidence: /workspaces/kprog-raw/formal241/. No bytecode generation, comparison, stock-checker load or production landing applies to this proof-only step.
