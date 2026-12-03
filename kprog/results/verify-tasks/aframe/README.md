# arm64 auxiliary-frame task

## aframe6: auxiliary-cell lifetime draft and generation blocker

Source commit: `34732ff8e8607bc77fe9f262a40c575eaab83032`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.
No B reached generation or a stock-verifier load in this step.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 0 |

The baseline cohort is `/workspaces/kprog-raw/aframe/affected.tsv`.
The retained `post-NseALb` read-set result has frame offset 680 bytes and
first refusal at B instruction 59213: `invalid write to stack R10 off=-664 size=8`.
This step restored the read-set candidate and added the retained lifetime draft.
The draft shares auxiliary cells for disjoint native-value lifetimes, retaining
separate cells for overlapping values. Twelve read-set checks, seven lifetime
checks, and the existing 156-form read-recovery check passed.

Generation of `post-NseALb` stopped before compilation in three separate output
directories. The first two failures named sparse-checkout omissions:
`kinsn/module/include/native_lab_trusted_wire.h`, then
`kprog/libnativeloader/src/native_loader.cpp`. Adding those tracked paths reached
the next failure in `kprog/trusted_service.py:216`: source identity resolves
`vendor/libbpf/include/asm/barrier.h` through the prescribed worktree symlink,
then requires the resulting shared-tree path to be relative to the task root.
The resulting `ValueError` prevents generation. The summary retains each attempt.

The draft is saved as `/workspaces/kprog-raw/aframe/aframe6-candidate.patch`
and `/workspaces/kprog-raw/worktrees-saved/kprog-aframe6-20261203T033804Z/`.
The worktree was dropped. No production change landed.
Raw checks, scripts, inputs, and generation receipts remain under
`/workspaces/kprog-raw/aframe/aframe6-*` and `gen-aframe6-lifetime*`.

Next step: make the worktree source manifest support the prescribed shared
libbpf header link while preserving content identities. Then create a fresh
worktree, include the two tracked header directories, apply
`aframe6-candidate.patch`, run `aframe6-check.py` and
`aframe6-lifetime-check.py` with the new worktree import path, and generate
`aframe6-1.tsv` into a new output directory using that worktree's
`kprog/verify/gen.py`. Load newly generated `post-NseALb` once with the stock
arm64 verifier. Continue the 44-program cohort if it gains acceptance.

## aframe7: lifetime candidate reaches BPF backend branch-span refusal

Source commit: `ae605df1597823e07a65a2c59723a20a1a8e27a8`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 0 |

The fresh worktree applied `aframe6-candidate.patch`. Twelve read-set checks
and seven lifetime checks passed. Adding tracked sparse paths
`kinsn/module/include`, `kprog/libnativeloader`, and `kprog/formal/generated`
provided the generation inputs. The prescribed read-only libbpf bind mount
allowed source-manifest generation. Default Git submodule diff traversal
failed because its mounted `.git` file points to the shared checkout's module
metadata; the saved candidate uses `git diff --ignore-submodules=all`.

The first `post-NseALb` generation attempt stopped at the missing tracked
`kprog/formal/generated/arm64_decode.h` include after 6.8 seconds. The next
attempt, with that directory present, reached BPF object generation and stopped
after 133.9 seconds with `fatal error: error in backend: Branch target out of
insn range`. The failing command compiled `trusted_arm64.bpf.bounds.bc` into
`trusted_arm64.bpf.o`. Both attempts remain under their separate raw directories.
No B object was produced and no stock-verifier load occurred. These are compiler
failures; they establish no new verifier verdict or P-side refusal.

Raw records and candidate: `/workspaces/kprog-raw/aframe/aframe7-*`,
`gen-aframe7-lifetime/`, and `gen-aframe7-lifetime-ready/`. The summary records
the candidate digest and the generation tool identities. The worktree was
dropped and no production change landed. Spark SSH access was unavailable;
the prepared lab TCG loader did not run because B generation failed.

Next step: start a fresh task worktree, include the three tracked directories
above, apply `aframe7-candidate.patch`, and inspect the auxiliary-binding
expansion in `kprog/arm64/arm64_sim_local_bpf.h` and
`kprog/arm64/micro-prog/generate_micro_sim_proofs.py`. Reduce B's branch span
while preserving the native-value read sets and lifetimes computed in
`kprog/arm64/micro-prog/arm64_abi.py`. The design sentence at
`kprog/docs/design.md:526` requires pointer semantics to map one-to-one to the
verifier's eBPF pointer operations. Generate `aframe7-1.tsv` once with the new
candidate, then load newly generated `post-NseALb` once. Continue the named
44-program cohort after a gain.
