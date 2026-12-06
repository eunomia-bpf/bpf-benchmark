aframe130: arm64 candidate verdict receipt

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Named Tracee cohort before: 0 accepted / 1 refused. After: 0 accepted / 1 refused.
Other applications: zero generations and loads in this task; application totals remain with the coordinator census.

Candidate source and verification-code commit: 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971, Update only the selected constant arm64 tag word.
Its restored predecessors are d7d4f58bf5, Recover arm64 induction and copy-tail candidate for state analysis, and 7586f2d527, Retain four-byte arm64 copy-tail positions.
These saved candidate commits remain outside origin/master. This task makes no production change.

The aframe129 pipeline completed generation (exit 0), comparison (different: rel .relkprobe/trusted sec kprobe/trusted), claim (exit 1: reserved), one guest load, index addition and worktree drop (exit 0).
load-next.rc is 0 and postprocess.done records indexed; worktree action recorded.
The indexed key is 8c3c27d27c1559d123966dac6d07bc55c594d6e1420da79f260e5b790197d9c0; lookup reports refused and matching_loads=1.
The prior B at a44b35e88a retains its recorded refusal. B at 1a379a3ce0 is refused after 16,777,217 processed instructions, with a 440-byte stack and first refusal instruction B14381.

B14381 maps through its BTF line record to generated C line 28184 and P0x21d0, cmp w13, #0x2 (native annotation at line 28182).
The BTF source text is the 32-bit read of ARM64_X13 into __a64_join_lhs.
All 3,407 generated-source BTF records agree with the retained rendering; there are zero mismatches.
The refusal message reports the processing limit. The stop location identifies where checking ended; instruction-evidence.json retains its instruction bytes, source mapping and checker lines.

Pipeline PID 211797 and servers 214098 and 205694 are absent in /proc. No signal was sent.
The aframe129 worktree is absent; its save is /workspaces/kprog-raw/worktrees-saved/kprog-aframe129-20261206T011411Z.
No background jobs remain for this task. No new B was generated or loaded in aframe130.
Raw evidence: /workspaces/kprog-raw/aframe130; original generation and guest output: /workspaces/kprog-raw/aframe129.

Exact next step: take one logging-only state capture of B at 1a379a3ce0 as a separate diagnostic, preserving its indexed refusal. Map state visitation to P0x21d0 and the previously measured P0x3318/P0x332c copy-tail ranges, then choose the next faithful lowering change from that candidate-specific measurement. The aframe129 capture belongs to B at a44b35e88a and does not establish this candidate's state distribution.
Blocker: the named request remains refused at the processing limit; no candidate acceptance was landed.
