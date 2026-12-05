Commits (saved; no production landing):
beedc529a6 Preserve the counted-loop candidate for x86 state analysis.
ac0452d039 Specialize saved-cell matching to the requested load width.
f74088b831 Preserve scalar word representatives across partial stack stores.
cab269b422 Select scalar word representatives from incoming native addresses.
9001dc2739 Reconstruct x86 derived frame addresses at their reloads (10 code lines plus evidence row).
Tetragon named cohort: 0/14 -> 0/14 accepted; 14/14 retain refusals. Other applications outside scope.
Mapped -520 to original LLVM slot 215, R3 = private root 192 + 24248; one store at B19902 and two reloads at B55089/B76394; live at entry to 16,305 machine blocks. Existing rematerialization eliminates that spill. Frame 528 -> 520 bytes (both rounded 544); structural checks 5/5 and arithmetic checks 4,100/4,100 pass.
Baseline bsame same: zero loads. Candidate bsame different; claim exit 1 reserved; one load indexed refused at B28080/P0x167b, four-byte write at -520, after 6,228 processed. Remaining original LLVM slot 216 has ten references.
Saved: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit41-20261205T235511Z. Worktree and compiler scratch removed. Compressed MIR and raw B/proof/logs retained. No background jobs.
Exact next step: restore the five saved commits, trace slot 216 (four bytes, alignment eight) from its zero store in block 12504/B28080/P0x167b through all ten accesses to its scalar/CFG lifetime, then shorten its lifetime or storage. Regenerate, compare with B at 9001dc2739, claim/load a changed unindexed B once, and land on a named gain.
Blocker: remaining 520-byte frame; no infrastructure blocker.
