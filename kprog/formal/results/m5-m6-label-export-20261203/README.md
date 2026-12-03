# Formal label correction and current-source export receipt

Production commit: `1e06017c4a195d3f8b2d5a472aabb5781881bf56` (landed and pushed).
The single production edit gives the second ordinary-C JCC expansion a
`_forward` fallthrough-label suffix. Both existing branch conditions and jumps
remain. The eBPF-specific macro ignores this label parameter. The change follows
the faithful-interpreter specialization sentence in kprog/docs/design.md.
Production diff: +1/-1 in kprog/arm64/arm64_sim_local_bpf.h. Proof edits: 0.

## Generated B comparison

The exact 20 request rows, before/after generation commands, generation records
and bsame comparisons are retained here. Raw B and complete per-request logs
remain in /workspaces/kprog-raw/formal71/{before,after}/. Both generations use
83ff7ecb934bd4ca361bcb2393f05eb1029c4999, with only the recorded header edit
present for the candidate. Generation completes 20/20 before and 20/20 after.
All 20 verifier-visible comparisons report `same`.

| Application | Generated before | Generated after | Same B |
| --- | ---: | ---: | ---: |
| Cilium | 5 | 5 | 5 |
| BCC | 5 | 5 | 5 |
| Katran | 1 | 1 | 1 |
| OTel | 3 | 3 | 3 |
| Tracee | 3 | 3 | 3 |
| Tetragon | 3 | 3 | 3 |

There are zero verifier loads and zero timing runs. These sample generation
counts are separate from application acceptance coverage. Verification-tool
commit: 2bd897813666ac8b475ef08c9d874681cc8c03e8; tree:
4e6f7d2c60fdf6a0a61a16d28b57414745bc4d3f. The worktree was removed by land.

## Source export and whole-package entries

`formal-build-2.sh` and `monitor.py` record the executed environment and commands:
CPUs 16-19, LEAN_NUM_THREADS=2, the existing serialized Lean compiler wrapper,
and an 8 GiB summed resident-PSS limit. `lake build` exits 1 after 93.21 s;
`make check` exits 2 after 2.14 s. Both stop at the same X86ContextSkb export.
The first launch with an 8 GiB virtual-address cap aborted before source export
(exit 134); its logs remain separate. The resident-PSS runs have no memory cutoff.

The actual complete Arm64CiliumCaller source now exports successfully:
26,867,629 bytes, 486,174 lines, 38,102 declarations, 37 packaged parts,
reconstruction_byteequal=true. This run's metadata is caller-packaging-after.json;
the earlier run's 26,564,297 bytes/37,519 declarations remain in
caller-packaging-before.json and their original historical receipt. Forty-five
regenerated Clight module files differ from the retained export inventory.
The whole-package generation dependency fails before Lean compiles affected
bindings, so no current-source proof-migration completion is claimed.

The exact next blocker is the GNU statement expression in
kprog/x86/x86_sim_local_bpf.h:542-548, X86_SIM_L_READ_REG_PTR. It expands through
READ_MEM_VALUE_DECL at line 1458 and READ_MEM_VALUE_INTO into
kprog/x86/x86_sim_inline.h:387. CompCert reports a syntax error after `(` before
`{` at column 456 while exporting build/x86_context_skb.bpf.c. The preprocessor
command succeeds; x86-statement-expression.json retains the three occurrences
in x86_sim_inline_read_mem_value and a short context for each. The complete
preprocessing output remains in /workspaces/kprog-raw/formal71/x86-preprocess.log.
The task's production-edit scope permits only the arm64 header, so this x86
source correction requires the next task's scope. The current exported source
was used directly, without an extraction override. make check's resolver
command selects 0 tests with 24 filtered before reaching this export failure;
subsequent check recipes do not execute.

## Recount and retirement

Run `python3 kprog/formal/results/m5-m6-label-export-20261203/recount.py`.
There remain 2,168 local modules: 367 Clight exports, 1,778 ClightRefinement
modules/11,710 source theorem or lemma declarations, and 22 other active
modules/140 declarations. All six retained O1/O2/O4 witness source hashes match.
Their exact scopes and current-source coverage status are recorded in
obligation-recount.json: four O1 witnesses, one O2 witness and one O4 witness;
new complete obligations are 0/0/0. The whole-operation census remains blocked
at current-source export. Source declaration totals are recorded independently.

Application-named proof source modules/declarations remain:
Cilium 568/4717 -> 568/4717; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0;
OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

All 662 manifest-listed retired paths remain absent (233+140+140+149).
Additional removals: 0. The 140 canonical simulator C headers remain.
All 1,240 frozen source files match the prior recorded manifest and session
start. The current source-binding/build requirement keeps M5 and M6 open.

Next: correct the ordinary-C pointer-read expansion starting from the named
x86 macro and actual inline callsite, with semantics-preserving production
source and B comparison; regenerate all Clight exports; migrate the changed
bindings; then run lake build, make check and the O1/O2/O4 operation census.
All commands ended. Background processes: none.
