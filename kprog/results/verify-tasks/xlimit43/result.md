# xlimit43 result

Candidate 0f70d78377 is preserved without landing. Tracee post-g3rXmG stays 0 accepted / 1 refused; changed B received one indexed refusal at B133847, processed 16,777,217, with BTF anchor B133842 at native P0x267d. Rounded chain: 480 B. No other request was generated or loaded.

Exact next step: restore 0f70d78377 in a fresh task worktree and extend the existing component-remainder lowering to the stack-backed capacity chain. Prove the relevant [rsp+8] load, checked request subtraction and final RAX SUB/store reaching definitions and capture dominance; capture capacity-minus-request on the native checked edge, then represent the later capacity-minus-copied update using that saved remainder and request-minus-copied, retaining early-zero copy semantics and the original flags. Current source emits zero component-remainder captures for this request; the existing matcher requires a callee-saved capacity register and does not admit the RAX reload.

Start from kprog/verifier_shaping.py:x86_component_remainders and append_x86_component_sub; kprog/x86/micro-prog/generate_micro_sim_proofs.py:captures and component emission; /workspaces/kprog-raw/xlimit43/source-evidence.json, refusal-mapping.json and post-g3rXmG.bpf.c.gz; /workspaces/kprog-raw/xlimit42/reaching.py and reaching.json. Compare newly generated B against xlimit43/gen before any claim/load. The present B already has its indexed verdict and is not loaded again.

No running jobs remain. Generation, frame analysis, comparison, one load and index addition completed. Compiler scratch is removed after preservation; the dropped candidate is retained by wt.sh.
