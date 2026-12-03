# Current-export formal migration recount

Proof commit: 3ba48a203b0f47c55030c7f8f55e6f6354f9459b.
Six reached proof modules now place their existing definitions in a
noncomputable section, matching the packaged Clight exports. Production delta:
0 lines. Proof metadata delta: +24 lines. The exact preservation audit confirms
all prior theorem statements and bodies remain byte-identical.

Run python3 kprog/formal/results/m5-m6-current-export-recount-20261203/recount.py
from the repository. The retained starting hashes and commit are inputs.
The current source has 2,214 local modules including the root: 413 Clight
export modules, 1,778 ClightRefinement modules with 11,710 theorem/lemma
declarations, and 22 other modules with 140 declarations.
Private declarations are included.

Application-named modules/declarations, before -> after:
Cilium 568/4717 -> 568/4717; BCC, Katran, OTel, Tetragon and Tracee each
0/0 -> 0/0. These inventories retain their stated source domains.

O1/O2/O4 scoped witnesses remain 4/1/1. The exact declarations, source hashes
and premises are in obligation-recount.json. New complete obligations: 0/0/0.
The signature filter finds 309 native-step theorem signatures in 262 modules,
204 also mentioning a Clight transition. candidate-signatures.json records
every signature and retained object hash; source spellings define this filter.
The full operation-to-certificate census remains open until current-source
compilation and domain composition complete. witness-build-evidence.json
records the successful current-build replay of the O4 source-wire theorem.

The predecessor full lake build exited 1 after 2773.67 seconds with peak
PSS 7,561,145 KiB; make check exited 2 after 1414.82 seconds with peak
PSS 7,564,446 KiB. Eight modules have source errors. Six report dependencies
on noncomputable exports. The other first errors are the stale source-site
binding in X86ShiftLeftSite.lean:42 and the label30 halfword-copy shape in
Arm64CiliumCallerConfigHalfCopy.lean:21. Exact per-module failures and terminal
check receipts are retained here; complete logs remain under formal73 on PVC.

The focused six-module build is continuing from
/workspaces/kprog-raw/formal74/build.sh on CPUs 16-19, LEAN_NUM_THREADS=2,
with the existing aggregate 8 GiB guard and serialized compiler wrapper.
active-processes.json records current PIDs and estimated finish.
The focused result will be written to formal74/focused.json and focused.log.
Whole-library validation after this proof metadata commit remains pending.

All 662 manifest-listed obsolete paths remain absent: 233 old proof modules,
140 generated Lean contracts, 140 JSON contracts and 149 generators.
Additional source removals: 0. The 140 canonical C headers remain.
All 1,240 retained frozen hashes match. Verifier loads: 0. Timing runs: 0.

Next: consume the focused build result, fix any reached source binding, then
migrate X86ShiftLeftSite against its actual ALU call statement and
Arm64CiliumCallerConfigHalfCopy against the current label30 reader's real
two-byte builtin. Run the complete lake build, fix its first reached error,
then make check and finish the operation/domain census.
