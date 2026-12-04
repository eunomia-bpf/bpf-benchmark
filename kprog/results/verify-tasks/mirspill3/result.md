# Scalar provenance checkpoint

Recorded 2026-12-04T11:10:57.594001+00:00.

Candidate commits `050f4e2ed8` (production +28/-6) and `0a6e5c7ee5` (production +1/-1) extend inherited `e35c51e749`. They recognize scalar-source map reads, full-width spilled map addresses, ALU32 results, tied identity/arithmetic operations, and actual call operands. Scalar data stored by the recognized memory-store assembly templates no longer creates an address dependency. Address, helper-argument and branch dependencies remain tracked. The existing CFG fixed point remains in use. There are no changes to source P, loader, checker, kernel or performance settings. The commits remain unlanded because the named requests gained zero acceptances. The existing worktree remains at `/var/tmp/kprog-worktrees/kprog-mirspill`, with its inherited expiry around 12:06 UTC; original coordinator processes were preserved.

## Outcomes

Named cohort: Tetragon 0/2 -> 0/2; Tracee 0/2 -> 0/2. Including the inherited retained post-Gx6qG2 acceptance: Tetragon 1/3 -> 1/3; Tracee 0/2 -> 0/2. These are pilot counts, not a census.

`post-EFJCpH` generated from `0a6e5c7ee545393a314f1a5b39c0bcf7b614c3ad` selects the same seven cells as the prior candidate. Its final object is `/workspaces/kprog-raw/mirspill3/final/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-EFJCpH/trusted_x86.bpf.o`. bsame.py reports `same ac4c36aca87f07dd97aec0fff84abe0e21a2d68cc2b4c969a0ddfac4ea55e096`; the existing refusal was retained and there was no new checker load or claim. Its `.bss.kprog_stack` is SHT_NOBITS, 4344 B. ELF relocation and scratch-register fixtures pass. The verification source commit, context and original verdict are retained in checkpoint.json and final/layer3/load-plan-x86.json.

`post-TNNfTY` selects zero cells on the final candidate. `post-MtIuQx` and `post-JJoagQ` select zero cells on `050f4e2ed8`; no new objects were emitted for those three requests. Their retained refusals remain attached to their previous B. All 28 focused checks pass, including guard/address uses, pointer/unknown loads, full-width spilled map-address provenance, partial accesses and actual versus unused helper registers.

The prompt's -528 B for post-EFJCpH is the first refusing instruction's stack offset. Its retained and final objects have a deepest direct stack access at -888 B, matching the 888-B PEI frame; the first refusing offset is not the total frame extent. Latest retained objects have deepest direct offsets: post-TNNfTY -520 B; post-MtIuQx -656 B; post-JJoagQ -680 B. The latter two prompt offsets (-632 B and -592 B) also describe first refusals rather than full extents. Baseline object paths and verdict provenance are in baseline.json and checkpoint.json. The final post-EFJCpH extent is unchanged at 888 B. There is no final-candidate B measurement for the other three requests.

## Next step

Start with `kprog/verifier_shaping.py:offload_scalar_spills_to_arena`, `/workspaces/kprog-raw/mirspill3/roots.log`, `/workspaces/kprog-raw/mirspill3/sinks.log`, the final selection JSON, and retained `.before.mir` files in `/var/tmp/kprog-tmp/mirspill/retained/`. On post-TNNfTY the only whole-cell scalar (411) reaches real helper/address uses; its dependencies remain protected. Other inspected cells have mixed scalar and pointer definitions. Next extend known read-only-global origins and inspect mixed-cell lifetimes for a sound frame reduction. Read-only-global classification was not implemented in this session. Generate only still-refused requests, compare B, and claim/load only a different B once. Land mirspill only after a named acceptance gain. Then consider the coordinator's 57 x86 plus approximately 40 arm64 oversized-frame cohort.

The direct generation helper expected post-EFJCpH metadata under gen-v2-x86, which was absent. `finish-final.py` used its retained xframe21 artifacts and completed object compilation and comparison successfully. No task-started generation or load remains running at this checkpoint. Durable scripts, logs, patches and per-source generation records are under `/workspaces/kprog-raw/mirspill3`. The original coordinator generation/load processes were not interrupted.
