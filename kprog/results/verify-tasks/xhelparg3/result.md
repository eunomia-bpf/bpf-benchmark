# Next step

Create a fresh task worktree from current master. Start with README.md, post-d0uhYQ-evidence.txt and programs.tsv here. Read kprog/formal/c/VerifierLoopShaping.h at X86_SIM_L_EXEC_CALL_MEM_STEP, kprog/x86/x86_sim_local_bpf.h at X86_SIM_L_HELPER_CLOBBERS and X86_SIM_L_HELPER_REGISTER_CLOBBERS, and kprog/verifier_range_shaping.h at X86_SIM_L_STACK_VALUES_CALL_FRAME.

Preserve caller stack type facts outside copy/fill's actual tagged write interval and native call frame. post-d0uhYQ demonstrates memset of a scratch_map value discarding an unrelated proc_info_map pointer saved in [rsp+8]. Keep register effects, call-frame effects, and actual native memory writes. Put the correction in the matching shared shaping pass, following the faithful-interpreter requirement in kprog/docs/design.md.

Extract post-d0uhYQ from kprog/results/verify-census-x86/20261203T1140Z/requests.tsv. Generate fresh B through the worktree's kprog/verify/gen.py. Compare it against the retained B named in programs.tsv with coordinator/tools/bsame.py; load a changed B once with kprog/verify/run_guest.sh and record its verification commit. Keep a retained verdict for identical B. Follow any newly exposed refusal before claiming acceptance. Map the other 12 requests to their P instructions and classify their causes. Land only with a gain and no accepted loss in the problem cohort.

Blockers: none observed. Completed: one B-side diagnosis. Pending: candidate correction and load, plus 12 diagnoses. The diagnostic worktree is dropped after preserving this receipt; no job depends on it.
