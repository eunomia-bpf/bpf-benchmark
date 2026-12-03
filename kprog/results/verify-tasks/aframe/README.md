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
