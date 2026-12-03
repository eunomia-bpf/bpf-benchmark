# x86 affine interval candidate

One batch generated all 17 named programs from candidate 65828a2a6735c5787077da6d29b7dd09dc7496c2. Each generated object has its own generation record. Canonical comparison retained 11 previous verdicts without another load. The six changed objects were each submitted once to the stock checker with the application's retained inner-map templates. Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. The worktree started at 0d1ebc827d.

| Application | Accepted before | Accepted after | Refused before | Refused after |
|---|---:|---:|---:|---:|
| Tracee | 0/15 | 0/15 | 15 | 15 |
| Tetragon | 0/2 | 0/2 | 2 | 2 |

These are counts for the 17 named requests. Master application census counts are unchanged by this session. No performance run occurred.

## Candidate and first errors

The pass-2 candidate expresses the existing LEA/CMP/JB condition as the equivalent interval on its source value. For unsigned 32-bit v, (v-111) >= 0xffffff92 is 1 <= v <= 110. The existing LEA destination and CMP flags remain emitted. Branch targets, full source-register bits, and input P are preserved. Independent entries at CMP/JB, aliased destination/source, and indexed LEA retain the existing lowering.

The candidate has 57 production additions and one deletion across kprog/verifier_shaping.py and kprog/x86/trusted_specializer.py. Syntax compilation and diff checking passed. The arithmetic check covered ten boundary/high-word cases plus 10,000 deterministic random 64-bit values; four recognition negatives retained the original source.

post-GZE1UT, post-Gx7hFK, post-ei9IjK, post-fQC7PG, post-i1uoaS and post-y674rb each changed from B39631, R3 max value is outside of the allowed memory range, processed=38538, to B38567, R2 invalid mem access 'scalar', processed=42951. Each has stack depth 424. Their native proofs were independently decoded: the original store is P0x1ca7, mov QWORD PTR [rdi+rax*1],rdx; the next refusing store is P0x1f86, mov QWORD PTR [rdi],rax. six-native-mapping.tsv records all six requests.

The candidate's register excerpt at B33098 records the original length in R6 with umin=1 and umax=110. BTF source records map B38567 to the 64-bit store macro and generated-C line 7669; that line maps to P0x1f86. The preceding P0x1f73 computes lea rdi,[rbx+rbp*1+0x8a]. In the checked path B38267 copies scalar R7 to R2, then B38567 stores through it. Its provenance cause remains a separate diagnosis; this session does not classify that store as a P-side defect.

The other eleven generated B objects are canonically identical to their retained objects, including both Tetragon requests. Their individual baseline errors and processed counts are retained in decisions.tsv and all-before-vlog-summary.tsv. Their P-side/B-side diagnoses remain pending.

## Disposition and handoff

Accepted gains: 0. Accepted losses: 0. The candidate was committed in its task worktree and saved, then wt.sh drop removed the worktree. It was not landed on master. Saved commit: 65828a2a6735c5787077da6d29b7dd09dc7496c2. Saved worktree patches: /workspaces/kprog-raw/worktrees-saved/kprog-xrange2-20261203T124940Z/. The ready-to-apply patch is /workspaces/kprog-raw/xrange2/affine-source-interval.patch.

Start the next session from result.md. Raw generation records, B, native proofs, logs, comparison records, input request rows and checking scripts remain under /workspaces/kprog-raw/xrange2/. artifacts.sha256 identifies the outputs. An initial guest stopped before B loading because the default inner-shape directory was absent; load-map-setup.log preserves that setup error. The successful load invocations used /workspaces/kprog-raw/verify-baseline-20261202/inner. There were exactly six new B load attempts and six refused verdicts.
