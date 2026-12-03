# X86 ordinary-C export step landed; helper-profile boundary retained

Production: a99e0009a4358f31acd4e7578589a063a157a48b Share x86 pointer and stack alias reads with ordinary C exports.
Production +35/-3 in the two authorized x86 headers. Proof changes 0.
Receipt: kprog/formal/results/m5-m6-x86-pointer-export-20261203/README.md.

Generated before -> after / same B:
Cilium 5 -> 5 / 5; BCC 4 -> 4 / 4; Katran 1 -> 1 / 1;
OTel 4 -> 4 / 4; Tracee 4 -> 4 / 4; Tetragon 2 -> 2 / 2.
20/20 bsame results same; verifier loads 0; timing runs 0.
Worktree landed and removed. Verification-tool commit in receipt/verify-commit.txt.
SKB host modes both pass 16 returns and 16 helper-refusal prefixes each.
Existing inline-binding case 9072 fails identically on baseline and candidate.

Actual SKB/XDP Clight exports succeed, both 30 parts and byte-identical reconstruction.
lake build exits 1; make check exits 2; no memory cutoff.
Current proof source inventory: Cilium 568/4717 -> 568/4717 modules/declarations;
BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
2164 current modules; 11850 source theorem/lemma declarations.
Retained source O1/O2/O4 witnesses 4/1/1; new complete obligations 0/0/0.
662 retired paths absent, additional legacy removals 0; frozen hashes 1240/1240 match.
Four stale generated SKB/XDP parts pruned by packaging; cleanup-log.md records them.

Exact next step: c/X86Helpers.c:17-33 has a separate state/arena/capacity binding.
Its helper expansion at c/X86HelperCalls.h:4:336 uses X86_SIM_L_READ_REG_PTR's
GNU expression facade for RDI/RSI. Adapt that actual C binding through the existing
x86_sim_local_bpf.h:542 READ_REG_PTR_INTO body, retaining lazy materialization;
then regenerate all Clight exports, migrate reached proofs, run lake build and
make check, and finish the O1/O2/O4 operation census. The receipt's
helper-statement-expressions.json gives short contexts for all 137 occurrences.
M5/M6 remain open. All commands ended; background processes none.
