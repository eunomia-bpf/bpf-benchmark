# Tracee loop storage and byte liveness

Request post-3EJcuD, x86 Tracee copy/fill. One generated B, one ordinary stock-checker load, one indexed refusal. No production change landed.

Recovered 7db62348b4 onto f019db2604 and implemented dead private-cell normalization at backward-branch joins. The pass clears an eight-byte storage group only when every logical cell sharing it is dead on entry. Live low words and address-taken slots keep their contents. MIR metadata precedes inserted instructions. Candidate c3570c071e9b665a471324fb9d0866654c207acf contains 555 production insertions and 6 deletions relative to f019db2604, including the recovered candidate, plus one freeze-ledger row. It follows design.md:134, faithful interpreter specialization before the stock check. Targeted checks for dead cells, live cells, live low words and MIR metadata passed, along with syntax and whitespace checks.

The completed cptracee7 diagnostic of B at 7db62348b4 contains 780,686 captured instruction visits. Repeated joins: B138303 (2,368), B138333 (2,368), B138342 (7,104), B138347 (1,184), B138438 (2,369), B138573 (2,369), B138583 (7,105). B138584 to B138585 has 7,105 captured visits.

At B138342, B138583 and B138585, fp-288 bytes 0..3 are live; first reachable reads before a write are B139168 and B139462. Bytes 4..7 have no reachable read before a write. At B138347 all eight bytes are dead. The captured fp-288 value at B138585 includes a signal_data_map pointer. Analysis includes both conditional successors and exact written byte ranges. All 745 frame-address constructions use -16 or -1, with no other indirect r10 uses; helper buffers cannot alias fp-288. Per-join byte sets and incoming edges are retained in byte-liveness.json and measured-joins.json.

B at 7db62348b4 retains its refusal at B138585, 16,777,217 processed instructions, stack 488 B, 140,027 instructions. B at c3570c071e has 141,209 instructions, stack 488 B. bsame reported different executable relocations. The index granted a first-load claim. The single load refused at B140698, 16,777,217 processed instructions, stack 488 B. Its verdict was added to the index and the claim released. Refusal instruction w1 = w1 maps to generated source line 19218, X86_OP_ALU_IMM on X86_RCX, width 32, addition of 5. Both B-specific refusals remain recorded.

Retained scope counts from cptracee3/cptracee5; no census refresh:

| Scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| Copy/fill combined | 33/43 | 33/43 |
| post-3EJcuD | 0/1 | 0/1 |

Worktree dropped after both jobs completed. Candidate saved at /workspaces/kprog-raw/cptracee8/candidate.patch and /workspaces/kprog-raw/worktrees-saved/kprog-cptracee8-20261205T174249Z. Object retained under /workspaces/kprog-raw/cptracee8/gen-x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD/trusted_x86.bpf.o. Generation PID 44655 and load PID 47298 completed. No task jobs or claims remain pending. Logs and index record remain on the PVC.

Exact next step: capture this new indexed B once using /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh and state_log.c, pointed at the retained cptracee8 object and request-context.json. It has no diagnostic capture yet. Measure repeated joins and storage states near B140698; recover c3570c071e in a fresh wt.sh worktree and start at kprog/verifier_shaping.py:reuse_frame_storage, split_scalar_storage and remove_redundant_word_identity. Preserve live low bytes. Only a changed B may get another ordinary load after bsame and an index claim. The processing-limit refusal remains the blocker; this candidate has no acceptance to land.
