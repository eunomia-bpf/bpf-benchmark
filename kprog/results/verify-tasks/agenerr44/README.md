# Tracee indexed copy-tail control flow

The named Tracee cohort remains 2/3 accepted: post-BYpc61 and post-JKA8lH retain their acceptances; post-xKDiTz retains its refusal at 16,777,217 processed instructions. Its source candidate is be46032e7401422cca9191fed09a53e72b95a186, landed as 5393b3f0ca87a4eaea4f085f4f156caa49e936e1. This session generated zero B, performed zero checker loads and made zero production changes. Application totals belong to the coordinator census.

The indexed stores measured in agenerr43 belong to an acyclic 4/2/1-byte copy tail at P0x3a68-P0x3aac. Its 18 instructions contain zero control-flow cycles. P0x3a88 branches backward to P0x3a70, which exits through P0x3544 or the byte store; that edge closes no loop. The retained generated-source instruction addresses match disassembly of the recorded native object.

Five entry definitions set w9 to 0, 8, 16, 24 and 32 at P0x34d0, P0x35c8, P0x3710, P0x3828 and P0x3a64. The optional four-byte store advances the index using OR 4, and the optional halfword store advances it by 2. The final optional byte store therefore has twenty even local offsets 0-38. Combining the five seeds and eight tail-bit combinations gives forty local cases. This local enumeration explains the captured index set; it makes no whole-program reachability claim.

At B33007, agenerr43 recorded 2,328 visits across those twenty index values. The byte write at P0x3aa8 and halfword write at P0x3a94 preserve distinct native widths. A step-two counting-loop conversion needs an equivalence argument for this acyclic branch sequence, including the wide-load recovery results, architectural registers and affected stack tags. The existing fixed-copy induction matcher has a real native backedge; this tail does not satisfy that premise.

measured-cause.json retains the instruction graph, native-object identity, forty enumerated local cases and the captured value distribution. analyze-tail.py reproduces the graph and finite enumeration from the retained source and agenerr43 distributions. Raw output is /workspaces/kprog-raw/agenerr44/. No background process remains. The task worktree was dropped with no production diff.
