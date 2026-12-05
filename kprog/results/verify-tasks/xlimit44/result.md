# xlimit44 result

Tracee post-g3rXmG stays 0 accepted / 1 refused. Candidate commits 7afaa61ef0 and 1c0811b8ed are saved without landing. The regenerated B received one indexed refusal at B157981 after 18,524 processed instructions; rounded chain 480 B. Generation emitted 14 stack-backed component captures. No running jobs remain.

Exact next step: restore 1c0811b8ed in a fresh task worktree and investigate the address interval at B157981, whose BTF anchor is B157676 in the fallback native MOV_LOAD at P0x31fd. Start from /workspaces/kprog-raw/xlimit44/refusal-instruction-context.txt, refusal-source-context.txt, refusal-mapping.json, candidate-verdicts/ and post-g3rXmG.bpf.c.gz. Trace the address register's reaching definitions and source-provenance dispatch in x86_sim_inline_fault_load and X86_SIM_L_READ_MEM_VALUE; preserve the native load semantics while carrying the proved address interval into its fallback. Then regenerate and compare against xlimit44/gen; load a changed B once through the shared index.

Source files: kprog/verifier_shaping.py:x86_component_remainders; kprog/x86/micro-prog/generate_micro_sim_proofs.py:captures and MOV_LOAD emission; kprog/x86/verifier_shaping.h. The capacity matcher step is implemented and has its changed-B verdict. Its changed B is not loaded again.
