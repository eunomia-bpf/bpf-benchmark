# Tracee independent numeric-copy optimization

Tracee named cohort: 0/2 accepted and 2/2 refused before; 0/2 accepted and 2/2 refused after.

| Request | Candidate source | Verdict | Stopping instruction | Processed instructions | Stack frame |
| --- | --- | --- | --- | --- | --- |
| post-LSEu4v | 93cf8a6b7e | refused | B225952 | 16777217 | 512 B |
| post-g3rXmG | 93cf8a6b7e | refused | B143734 | 16777217 | 424 B |

Candidate 93cf8a6b7e restores the xlimit2 numeric eight-byte copy candidates and optimizes the numeric byte-copy function independently before a standard LLVM forceattrs/always-inline/globaldce step. It preserves recovered byte reads, ordered stores, completed extent and the early zero-byte exit. The final generated B contains one ELF FUNC symbol for each request. The small compiler input also retains only its entry function after late inlining. Production delta is +87/-9 lines; freeze records add two lines. The design sentence is kprog/docs/design.md:134: specialize the faithful interpreter I to P, compile the resulting C to B and submit B to the stock verifier.

Generation used two workers on CPUs 8-19 with a 6 GiB per-process virtual-memory limit. post-LSEu4v completed in 482.2 s and post-g3rXmG in 116.3 s. Both source-start and source-end commits are 93cf8a6b7e. bsame.py found different executable sections and relocations against each retained xlimit2 B. Both vindex claims returned 1; each B was loaded once, and both index additions returned 0. The verification source is 93cf8a6b7e; load-identity.json preserves the actual loader component hashes.

The processing limit persists after independent copy optimization and late inlining. post-LSEu4v maps to the generated native stack load into RAX from RSP+16 at source line 12915. post-g3rXmG maps to the generated TEST of RCX at source line 10889; its checker window includes the cycle B143729..B143771 and a surviving scalar stack slot at -256. instruction-evidence.json preserves the BTF source lines, DWARF mappings and frames. Each checker window preserves the final twenty lines around its stopping instruction.

No production change landed. Candidate commit and patch are saved at /workspaces/kprog-raw/worktrees-saved/kprog-xlimit3-20261205T063025Z and /workspaces/kprog-raw/xlimit3/candidate.patch. Raw B, proof objects, generation records and checker logs remain under /workspaces/kprog-raw/xlimit3/. Earlier verdicts remain recorded with their own B and source. The task worktree was dropped, compiler intermediates removed, and generation and loading finished.
