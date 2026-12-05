Tetragon named requests: accepted 0/14 before, 0/14 after. No production change landed.

Saved production candidates: c19b8e39ee (condition-byte scalar dataflow), 9285e82df0 (fixed-stride induction), fed77039a2 (unsigned fill intervals), and 10f7071287 (eight metadata nibbles per 32-bit word).

Measured cause: existing ca7f19a68c capture has B66858/B66860-B66866/B66868 at 3604 visits, mapped to P 0x234d; R1/fp-16 differ only in metadata cells 8/9 (tags 0/9). B63956-B63958 have 3082 visits and map to P 0x22a5/0x22a8, with R1/R3 zero or u32 intervals. Full evidence: instruction-evidence.json and state-word-breakdown.json.

The new layout passed 3500000 cell comparisons and generated one different B at 10f7071287. One reserved load refused at B2196 after 979 processed instructions; static frame 496 B. BTF maps it to P 0x61f, mov QWORD PTR [rsp+0x70],rax. The verdict is indexed. Retained prior B keeps its processing-limit verdict. No repeated loads occurred.

Exact next step: restore the four candidates in the next task worktree, inspect /workspaces/kprog-raw/xtetlimit23/new-refusal-{state,mapping}.json, and retain the signed stack-offset interval at B2196/P 0x61f with 32-bit metadata packing. Generate the named shared B, compare against /workspaces/kprog-raw/xtetlimit23/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o, claim, and load a different B once. Land after a named gain.

Blocker: this candidate's B is refused on the stack-offset interval before the measured high-visit region. No background jobs remain. Candidate save path and removal are in /workspaces/kprog-raw/xtetlimit23/drop.log.
