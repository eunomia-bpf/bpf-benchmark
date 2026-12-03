# Tetragon nested scan iterator: 16 GiB checker results

Session xfacomplex6, 2026-12-03. Each retained candidate was loaded once, serially, in one 16 GiB guest with two vCPUs on host CPUs 8-19. The guest completed with exit code 0; each program load returned rc=2, refused. Its dmesg contains no OOM-killer record.

| Request | Before: 3 GiB candidate load | After: 16 GiB candidate load | Last B index | Processed instructions | Peak states | Total states |
|---|---|---|---:|---:|---:|---:|
| post-0s9h2j | rc=-9, no checker verdict | refused, instruction-analysis limit | 13433 | 16777217 | 365817 | 648171 |
| post-5K7kE9 | rc=-9, no checker verdict | refused, instruction-analysis limit | 13402 | 16777217 | 372053 | 655765 |

The checker's message for each is `BPF program is too large. Processed 16777217 insn`. Both report a limit of 16777216 and max_states_per_insn 129. Stack depths are 344 and 328, respectively. These B indices mark where analysis exhausted its budget.

Tetragon named targets: 0/2 accepted before, 0/2 accepted after. The previous receipt retains 35 accepted Tetragon requests in its application baseline. This session supplies no new application census. BCC, Cilium, Katran, Tracee and OTel have no new results here.

## State evidence and provenance

The active-iterator checkpoint for post-0s9h2j is at B5447/5448: outer iterator depth 7688, fp-216=7687, fp-200 has umin=7688 and umax=0xffffffff. B5491 compares R2=7687 with R8 carrying that range. For post-5K7kE9 the corresponding checkpoint is B5473/5474: outer iterator depth 9425, fp-216=9424, fp-200 has umin=9425 and umax=0xffffffff; B5517 compares those values. Both checkpoints retain an exact progressing scalar and a changing lower bound while another inner iterator is initialized. The candidate's nested iterator form still reaches the analysis limit. These observations leave a faithful form with convergent state open; they do not establish that every translation must be refused.

Candidate generation source: 36814bb768ecde6ea6aa2e63eb3e4a1ded8027de plus `/workspaces/kprog-raw/xfacomplex4/candidate3.patch`, SHA-256 c2d5d15aa33561b7624d20c17471c738d4f91b64d56135204b591be327e52326. Its generation receipt names verification implementation 7af777daa2130dff6b77289e410a0e3e1cdbb473.

This session loaded the retained objects under `/workspaces/kprog-raw/xfacomplex4/gen3/` using verification implementation c6db3ef927932077af2c9cbe7b9507c483d222f9 at repository e06492dec0cb44c3bc581aa007588af2bf3fbecf. The loader and verify_guest.py hashes agree before and after. Native P, generated B, proof and log hashes are in diagnosis.json; state and refusal excerpts are in evidence.txt. Raw logs, request rows, guest command, kernel hash and load timestamps remain under `/workspaces/kprog-raw/xfacomplex6/`. No source or verification implementation changed; production lines landed: zero.

## Handoff

This session completes the retained-candidate verdict step. Next, create task worktree xfacomplex7 from current master through wt.sh, inspect the exact fp-216 scan scalar and fp-200 length-range dependency at the iterator back edge, and construct a faithful form whose abstract loop state converges while preserving native zero-length handling, equality exits and the full loaded u32 range. Generate changed B in that worktree and load it once per named request. Start from this receipt's evidence.txt and diagnosis.json, `/workspaces/kprog-raw/xfacomplex4/candidate3.patch`, `patch-iterator.py`, the saved patch `/workspaces/kprog-raw/worktrees-saved/kprog-xfacomplex4-20261203T062446Z/uncommitted.patch`, and `/workspaces/kprog-raw/xfacomplex/native-loops.json`. The present candidate has no gain to land. No further load of this retained B is needed.
