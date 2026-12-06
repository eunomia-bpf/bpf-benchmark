Arm64 post-JJoagQ: refusal mapped; bounded step complete.

Tetragon named cohort: 0/1 accepted before; 0/1 after. BCC, Cilium, Katran, OTel and Tracee: 0 named requests each before and after. Fourteen other frame-group requests remain unstarted because their generation depended on a gained, landed post-JJoagQ verdict.

No production change landed. Candidate 03c2eab4edaabd1520184dd17b6b788063b6f37b (Preserve proven arm64 frame offsets at native stack accesses) remains saved with its prerequisite chain. The predecessor finalizer completed and removed its worktree. Neither master nor origin/master at c2b4983409 contains the candidate. Earlier receipt commits: ea4b9f0bf1 and ce03d1dc98.

B at 03c2eab4ed is refused at B97079 after 1,852 processed instructions. Its verification implementation is c65d03ba6587a59916d4e33853e8757c12664b10. The retained index key is 682da61b07d83f7f296f25cd21d8559fb8ecc4dbbe233ae722419d9792c665b0. Read-only lookup retained the refusal. This task generated zero objects and made zero claims or loads; the predecessor's bsame comparison was different and its one load remains indexed.

B97077 falls through when w1 equals relocation-address tag 7; B97079 is call -1 with no relocation. BTF maps this block to the 64-bit load x19 = *(x20 + 96), uniquely P0x3f8 in the retained native proof. At candidate source, arm64_sim_local_bpf.h:1399-1402 and :1569-1572 reject a nonzero displacement on relocation-address loads. Native P0x30 calls bpf_map_lookup_elem for process_call_heap, and P0x3c assigns x20 = x0. The lowering path that permits tag 7 at P0x3f8 remains to be traced; no source-semantic conclusion is assigned without that trace.

Next step: Restore 03c2eab4ed and its saved prerequisite chain in one task worktree. Trace x20 tag and payload from P0x30/P0x3c through calls and physical spills to P0x3f8, establishing the first mismatch against native map-value provenance before changing lowering. Preserve the existing semantic rejection paths. Generate the changed post-JJoagQ B only, compare against the retained object with bsame.py, and claim/load it once only when different. Expand to the fourteen requests after a gained verdict lands.

Evidence: /workspaces/kprog-raw/atetframe106/instruction-evidence.json and analyze.py. The predecessor's logs, objects, comparison and indexed verdict remain under /workspaces/kprog-raw/atetframe105/. Saved candidate chain: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe105-20261206T052154Z/.

Handoff to post-BZEDvA task: /workspaces/.agent-state/kprog-lanes/coordinator/cx/atetframe104/from-atetframe106.md.
Background jobs started by this task: none. Blocker to fourteen-request expansion: post-JJoagQ remains refused and unlanded.
