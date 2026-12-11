# AArch64 counted-loop continuation

Production candidate `6302e7333af0ea19df720f44386e31771a0568ae` carries the reviewed countdown, stride-eight copy and unsigned comparison representation from `19119bc711916e4d913ab61a4166b6a9c7c8a105`. The design basis is `kprog/docs/design.md`, Safety Transfer: preserve native memory accesses, control flow and arithmetic flags. Its production source is identical to that earlier candidate. Seven current four-column freeze entries cover the changed paths.

The verification unit suite passes: 33 tests. One-worker generation from this task commit completed in 70.1 seconds for `post-5sOQk2`. Its B matches the retained gen6 B under executable sections, relocations, maps, data and BTF comparison: digest `6cea5e73bc48b9ac7a61198936aff566c966d4af3acffe0da0659d8025997551`. The exact B receives one observation.

The original gen6 reservation for `post-5sOQk2` had no guest process and no verdict file. Its first diagnostic load resumed with one worker and a 16 GiB guest. Driver PID 19790; guest PID 19791. Durable command and outputs: `/workspaces/kprog-raw/cxa-counted2/observe.py`, `guest.log`, `verdicts/<request>.json`, `verdicts/<request>.log.gz`, and `index-add.log`. The driver records a completed accepted/refused observation under the original `cxa-countloops` reservation. The guest reads only persistent files and uses the shared verification entry at `6cb38cea45`.

The retained ARM64 kernel is Linux `7.0.0-rc2+`, Image SHA-256 `0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`. The requested Linux 6.19.6 check remains unperformed. No kernel, benchmark setting, native P, paper or verification loader was changed.

Retained AArch64 acceptance remains 277/349, or 277/326 verifiable requests. There is no new acceptance to land or associate with twins yet. Previous observations remain indexed with their B and generation source.

Continuation: inspect the completed filter observation before generating another B. On refusal, inspect its exact instruction. On acceptance, resume the gen6 first loads of the execve representative and the single distinct control B sequentially using the existing reservations and workers=1. The second control is an exact twin. The current source commit is retained in the shared object store and saved worktree patch series; restore it through a fresh cxa task worktree, land the accepted source through wt.sh, and harvest only accepted exact twins. The existing native/request twin manifest is `/workspaces/kprog-raw/cxa-countloops/twins.json`. No second load of the pending filter B is needed.
