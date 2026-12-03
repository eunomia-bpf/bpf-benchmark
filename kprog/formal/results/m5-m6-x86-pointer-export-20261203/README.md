# X86 pointer export and current-source build receipt

Production commit: `a99e0009a4358f31acd4e7578589a063a157a48b` (landed and pushed).
The two authorized x86 headers share pointer materialization through
READ_REG_PTR_INTO and expose ordinary-C pointer and stack-alias adapters.
The stack-alias adapter uses its existing statement body. Production diff:
35 added lines and 3 removed lines. Proof changes: 0. The commit names the
faithful-interpreter specialization sentence in kprog/docs/design.md.

## Generated B and existing semantic checks

The 20 unique x86 requests generate before and after the change. Every
coordinator/tools/bsame.py comparison reports `same`. Application counts
before -> after / same: Cilium 5 -> 5 / 5; BCC 4 -> 4 / 4;
Katran 1 -> 1 / 1; OTel 4 -> 4 / 4; Tracee 4 -> 4 / 4;
Tetragon 2 -> 2 / 2. These are sample generation counts. Retained per-request
verdicts carry forward. Verifier loads: 0. Timing runs: 0.
The verification-tool commit is recorded in verify-commit.txt.
Raw B, complete generation logs and generation metadata remain under
/workspaces/kprog-raw/formal72/{before,after}/. The source base, both candidate
patches, request identities, B hashes, source snapshots and comparison commands
are retained here. Candidate macro line wrapping changed during generation;
candidate-formatting.json records the two source identities and token-preserving
line wrapping. Generation records retain both attempts where generation observed
that formatting change. The task worktree was removed by wt.sh land.

The existing SKB host tests pass in native UAPI and full-pointer adapter modes:
each reports 16 live-context returns and 16 helper-refusal prefixes. The existing
inline-binding test fails at case 9072, cell/stack-origin/width/lane binding,
on both the baseline headers and the candidate. All three check logs and exact
commands are retained. No oracle was changed.

## Current-source export and build boundary

The actual X86ContextSkb and X86ContextXdp exports succeed. Both package into
30 parts with byte-identical reconstruction. The SKB export is 21,709,944 bytes
and contains 12,177 declarations; XDP is 21,618,182 bytes/12,155 declarations.
The canonical SKB export hash equals the task-worktree candidate export hash.
Both new wrapper functions occur in that export. The ordinary arm64 caller
export also succeeds; current and previous packaging metadata are retained.

The recorded commands use CPUs 16-19, LEAN_NUM_THREADS=2, the retained serialized
Lean compiler wrapper and an 8 GiB summed resident-PSS guard. lake build exits 1
after 59.62 seconds; make check exits 2 after 1.02 seconds. Both finish without a
memory cutoff. The exact next refusal is c/X86HelperCalls.h:4:336 during
X86Helpers export. That profile has its own state/arena/capacity binding and
expands X86_SIM_L_READ_REG_PTR through a GNU statement expression. The first
helper, bpf_map_lookup_elem, expands it for RDI and RSI. The short contexts in
helper-statement-expressions.json record 137 such expressions across the profile.
This profile does not include the inline-binding adapter. The whole-package
generation dependency stops before affected Lean bindings compile.

Next: adapt the actual state-bound X86Helpers.c pointer-read facade to ordinary
C using READ_REG_PTR_INTO, preserving state, arena, capacity and lazy tag-dependent
materialization. Start with c/X86Helpers.c:17-33, c/X86HelperCalls.h:4, and
x86_sim_local_bpf.h:542. Regenerate X86Helpers and the remaining Clight exports,
migrate the reached proof bindings, then run lake build and make check.

## O1/O2/O4 and M6 recount

Run python3 kprog/formal/results/m5-m6-x86-pointer-export-20261203/recount.py.
Current source inventory: 2,164 modules including the root; 363 generated Clight
modules; 1,778 ClightRefinement modules/11,710 theorem or lemma declarations;
22 other active modules/140 declarations. All six exact retained O1/O2/O4
witness source hashes match. Retained source witnesses are O1=4, O2=1, O4=1;
new complete obligations are 0/0/0. Their exact public scopes remain in
obligation-recount.json. The complete current-source operation census remains
at the export boundary above.

Application-named proof sources before -> after, modules/declarations:
Cilium 568/4717 -> 568/4717; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0;
OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
All 662 manifest-listed retired paths remain absent; additional legacy removals
are 0. The 140 canonical simulator C headers remain. All 1,240 recorded frozen
source files match. Export packaging removed four stale generated part files;
their exact paths and prior hashes appear in removed-generated-parts.json and
kprog/docs/cleanup-log.md. Sixty-two current generated module files differ from
the initial inventory. M5/M6 closure remains open.

All task commands ended. Background processes: none. Expected finish: completed
commands have terminal receipts. The exact next step and source paths are above.
