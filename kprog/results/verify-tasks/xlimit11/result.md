# Tracee independent saved-cell tag candidate

Named cohort before: Tracee 0 accepted / 1 refused. After: Tracee 0 accepted / 1 refused. Other applications were not generated or loaded. No production change has landed. The retained refusal stays attached to B at 04539b6ab1: 16,777,217 processed instructions; 424-byte stack.

Candidate source: 8e0f6cbfd5662ea4c27849e71c20d35f609f179e, task worktree /var/tmp/kprog-worktrees/kprog-xlimit11. Production diff and exact history are retained at /workspaces/kprog-raw/xlimit11/candidate.patch and in this worktree. Candidate commits:

f591b4b012 Keep saved x86 cell tags independent at native joins
c4fb882f66 Bind independent saved tags through inline interpreter calls
ac0216bac3 Preserve saved-cell volatility in independent tag bindings
926d0eaf7b Close the independent saved-value initializer macro
8e0f6cbfd5 Materialize independent saved tags at fused-copy boundaries

The saved xlimit9 candidate was recovered. Native R8 is loaded at 0x2b09, shifted at 0x2b10, zero-extended by INC R8D at 0x2b14 and masked to 4095 at 0x2b17. Stack+8 receives the zero-extended subtraction result from EAX at 0x2ac6/0x2ac9; RDI reloads it at 0x2b1e before SUB EDI,R8D at 0x2b23. The earlier stack+8 stores are listed in /workspaces/kprog-raw/xlimit11/native-stack8.txt; native-terminal-definitions.txt retains the nearby instructions. definition-evidence.json records these definitions and the retained tag decode at B146881-B146896.

The retained stack tag is extracted from a word shared with other saved cells. The candidate uses independent tag locals, by-reference inline bindings and the existing copy-boundary metadata materialization for each tag. Tag values, pointer volatility and load/store dispatch remain represented. These terminal joins have no measured per-instruction state ranking; the representation change is a candidate, and no processing-limit improvement is claimed.

Transient tag-value/independence and inline binding contract compilations and executions passed (both rc=0). Four preceding generation attempts ended before B generation while adapting the inline binding and copy-boundary storage to independent tags; each attempt's state, generation log and per-request output are retained in /workspaces/kprog-raw/xlimit11/attempt1 through attempt4. They produced no new checker verdicts.

Current job PID 656503; snapshot phase generation; expected finish about 2026-12-05T09:04:26.296212+00:00. It generates only post-g3rXmG from the task worktree under 6 GB, compares B using bsame.py, and claims/loads/adds a changed B once. Guest loads run outside the generation limit. Persistent outputs: /workspaces/kprog-raw/xlimit11/state.json, gen/, verdicts/, load-identity.json, run.log, generate.log. The live state.json is authoritative after this snapshot.

Exact next step: read /workspaces/kprog-raw/xlimit11/state.json and run.log. If still running, retain PID and worktree until output exists; do not restart the job. If accepted, inspect its bsame/claim/add records and run bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land xlimit11, then update cohort counts to Tracee 1 accepted / 0 refused and commit the final receipt. If refused or generation failed, inspect only the refusal instruction summary with vlog.py or the short generation diagnostic, preserve this candidate and its verdict, and continue from kprog/verifier_range_shaping.h, kprog/x86/x86_sim_inline.h and kprog/formal/c/VerifierLoopShaping.h. If this candidate has no gain, use wt.sh drop xlimit11 before its 3-hour TTL; preserve the raw results. Do not reload unchanged or already claimed B. Remove only this task's compiler intermediates after the job has finished.

Acceptance blocker: retained processing limit; the candidate's generation/comparison/first-load result is pending. No timing or paper work was run.
