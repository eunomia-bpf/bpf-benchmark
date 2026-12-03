# xcensus2 continuation

Completed step: census receipt and recorded checker/compiler causes. Production changes: none. No verification jobs were started in this session.

Counts (baseline accepted/loaded -> retained scalar24 accepted/loaded): BCC 19/25 -> 20/25; Cilium 33/64 -> 33/64; Katran 0/1 -> 1/1; OTel 2/14 -> 6/14; Tetragon 17/117 -> 19/116 with one generation error; Tracee 17/167 -> 17/167. Total 88/388 -> 96/387. Three additional requests have no recorded P.

post-12BpXc and post-hrK7nx both hit the checker limit at B193 after 16777217 processed instructions. Their B source commit is f129a8da515bdf01bbcb2f4152a954af43691d02. The exact introducing commit remains pending.

post-JnVyYp failed in llc-18 object emission from packed MIR: BPF stack limit exceeded with -bpf-stack-size=4096. Its complete generation identity and backend diagnostic are recorded.

Exact next step: bisect newly generated B for post-12BpXc and post-hrK7nx over the interval 58195ec653..f129a8da51, using a task worktree and kprog/verify per-program loads. Begin with README.md, diagnosis.txt and the two rows of verdicts.tsv in this receipt; inspect kprog/x86/x86_sim_local_bpf.h, kprog/x86/micro-prog/x86_abi.py, kprog/x86/micro-prog/generate_micro_sim_proofs.py and kprog/x86/packet_bounds_ir.cpp. The corresponding request rows are in /workspaces/kprog-raw/verify-fix-scalar24-20261202/requests.tsv. Keep source patches and matching packet-bounds identities for historical generation. After locating the turn, fix forward and check freshly generated B for all 25 BCC requests. Assign the recorded post-JnVyYp frame-allocation cause independently.

Raw session evidence and receipt builder: /workspaces/kprog-raw/xcensus2/. Full retained logs and B objects: /workspaces/kprog-raw/verify-fix-scalar24-20261202/. Baseline: kprog/results/verify-baseline-20261202/.

Continuation boundary: the census/diagnosis step is finished. BCC bisection and its forward fix have not been executed. There is no runtime or access blocker.
