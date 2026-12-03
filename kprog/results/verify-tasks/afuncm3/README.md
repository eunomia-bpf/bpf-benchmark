# arm64 whole-word packed-tag writes

Landed production commit e844148e79a5ccb57668a883832d0a13f0f5bc3e changes two lines in arm64_sim_local_bpf.h: volatile tag-word pointers in ARM64_SIM_L_TAG_SET and ARM64_SIM_L_SCALAR_STACK_INVALIDATE. The arithmetic, tag meanings and program behavior are preserved. Whole-word accesses retain neighboring checker-visible tag bits. This follows the faithful-interpreter specialization and ordinary stock-verifier analysis in kprog/docs/design.md.

| Application, named requests | Before accepted / loaded | After accepted / loaded |
|---|---:|---:|
| Cilium, post-PifVKb | 0/1 | 1/1 |
| Tracee, post-HXZjsk, post-7wxpvs, post-HV0meE, post-NseALb | 1/4 | 2/4 |

These are named-task counts. Application-wide counts come from the coordinator census. The afuncm2 batch supplies the Tracee after results and accepted control: post-HXZjsk accepted, 260144 processed, stack 368; post-NseALb accepted, 391508 processed, stack 480. Its committed receipt is 8d2cf6b0d7b2f0eae712c35e043006d27c4da41f, kprog/results/verify-tasks/afuncm2/.

This session regenerated post-PifVKb from base 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 plus candidate.patch, then loaded the new B exactly once in one KVM guest on spark-9773. vlog.py was the first checker-log inspection: accepted, 4252 processed, stack 248. The baseline was refused B2561, invalid func unknown#-1, 1419 processed. The guest completed with ACENSUS2_GUEST_STATUS:0 and powered down. No timing run was made.

The verification-tool commit is c6db3ef927932077af2c9cbe7b9507c483d222f9; provenance.json records each verification source commit, input hashes and kernel hash. The current-master generation and load are fresh; the unchanged afuncm2 objects were not loaded again. evidence.tar.gz preserves the fresh generation/load records, candidate identity, guest completion and previous verdict summaries.

The session ends after the requested first landing step. post-7wxpvs remains refused at B18283, 10704 processed: the checker keeps the original u16 maximum at 65535 after a shifted-copy comparison, and refuses a write at offset 65672 of event_data_map value_size 32536. post-HV0meE remains refused at B19455, 51397 processed: the byte-copy loop reads arena offset 88+168=256 of value_size 256. Whether either range is missing from B or absent in P remains to be determined. Preserve either genuine refusal.

Exact next step: create a new task worktree at master, inspect native proof instructions and reconstructed source for post-7wxpvs generated lines 3750/3756 and post-HV0meE lines 2618/2750. Compare native bounds with the retained B/checker windows before changing translation. Start from /workspaces/kprog-raw/afuncm2/post-7wxpvs-checker-window.txt, post-7wxpvs-object-window.txt, post-HV0meE-checker-window.txt, post-HV0meE-loop-window.txt, requests.tsv and gen/; generator sources are kprog/arm64/micro-prog/generate_micro_sim_proofs.py and kprog/arm64/arm64_sim_local_bpf.h. The afuncm3 worktree was landed and removed. No task process remains.
