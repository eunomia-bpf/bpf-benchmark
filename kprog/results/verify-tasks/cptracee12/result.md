# Result and exact next step

Measured cause recorded; acceptance remains 0/1 for the named x86 Tracee request. Candidate 993440e11f is saved and unlanded at:
/workspaces/kprog-raw/worktrees-saved/kprog-cptracee12-20261205T191051Z

Create a fresh task worktree at current master and restore 993440e11f from its saved patch or object. Start from:

1. evidence.json and /workspaces/kprog-raw/cptracee12/cptracee13-source-load.txt. The actual ctx spill is fp-320 and remains typed. The scalar originates in simulated native stack arena offset 160 at B146772, then uses fp-312. Avoid treating those two cells as one normalization problem.
2. kprog/x86/x86_sim_local_bpf.h: X86_SIM_L_LOAD_ADDR_TAGGED_INTO, the native-stack load/store representation, and X86_SIM_L_HELPER_CTX_PTR. Also inspect the existing context/stack provenance analysis in kprog/verifier_shaping.py and trusted_specializer.py. Prove all reaching definitions and aliases for P 0x441e (RSP+160), starting with stores at P 0x465 and 0x702. Preserve the source value and its context identity in lowering where that proof holds.
3. kprog/verifier_shaping.py: automatic, reuse_frame_storage and frame_allocation. The selected entry/helper frames are 512+16 B (544 B rounded); an unchanged 16 B helper requires entry <=480 B.
4. /var/tmp/kprog-tmp/cptracee12/x86/ contains the retained before/packed MIR and generated source. The baseline fp-288 maps to frame ID 35 in /workspaces/kprog-raw/cptracee12/baseline-offsets.json; the generated layout differs. Compiler intermediates can be regenerated from the saved candidate if lost.

Generate only a changed B for this named request, compare with the retained cptracee12 B using bsame.py, and follow vindex claim/load/add only when needed. The unchanged B retains its indexed refusal. Land only after this request gains ordinary static acceptance.

No generation or load job is running for this task; both recorded jobs completed. No background PID or expected finish time remains. The persistent evidence is under /workspaces/kprog-raw/cptracee12/. Blockers are the simulated-stack context provenance proof and the rounded frame chain.
