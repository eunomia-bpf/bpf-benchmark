# Ordered arm64 MIR basic-block labels

Production commit `ff1964cf87e6f4bd19150da36974a289477e66e2` adds `-basic-block-sections=labels` to llc's ordered-MIR object-emission command. The option preserves labels for asm-goto long-edge destinations. The production diff has two added lines and one removed line, containing one new option.

The two B objects were generated from source commit `f86f7acc24fc6815504d8294ae95c88fd5c3fed1` plus that option in the inherited amircrash4 worktree. `input-identity.json` records generation details and SHA-256 values for B, proof objects, native inputs, metadata, map shapes and verification tools. The candidate was committed as `c43fac3f503d4ab40692efea6cbf40a2cb8a6ed2` and rebased by `wt.sh land amircrash4` to the production commit above; landing pushed master and removed the worktree.

Each candidate B was loaded once in a separate arm64 KVM guest on Spark1 (`spark-9773`), using verification-tool commit `7af777daa2130dff6b77289e410a0e3e1cdbb473`. The guest reported kernel `7.0.0-rc2+`, completed with `ABBLABELS_GUEST_STATUS:0`, and powered off. `spark-identity.json` records kernel and native-link hashes. The input-archive hash matches between the Workspace and Spark.

| Application | Request | Before | After | B instruction | Processed instructions | Stack depth |
| --- | --- | --- | --- | ---: | ---: | ---: |
| tracee | post-1Pr8DN | accepted (retained atrlimit8/atrlimit9 baseline) | accepted | — | 4,892,966 | 424 |
| tetragon | post-5sOQk2 | refused (retained acensus2) | refused | 6534 | 7,059 | 360 |

The retained post-5sOQk2 acensus2 log reports `R2 unbounded memory access, make sure to bounds check any such access` at B8586, with 1,149,787 processed instructions. The new candidate is refused with `math between map_value pointer and 4294967168 is not allowed` at B6534 (`r6 += r7`). The preceding state has R6 pointing to `buffer_heap_map` (value size 4352, offset 4096); B6518 reloads R7 as `0xffffff80` from fp-320. B6522 and B6525 take the w5=6 branches to B6534. `post-5sOQk2-refusal.txt` retains the register state and branches. Determining the matching P arithmetic is a separate compiler-correctness task.

## Counts

For the two named requests, accepted counts are tracee **1 → 1** and tetragon **0 → 0**. Both newly generated objects reached the stock checker. This step makes no whole-application census claim.

`census-before.json` preserves the coordinator's acensus2 load-index snapshot before landing. Its accepted/refused counts are bcc 23/0, cilium 17/10, katran 1/0, otel 4/1, tetragon 45/58, tracee 46/11. The coordinator's census at master supplies the next whole-application counts.

## Handoff

Raw inputs, package and load scripts, logs and results remain at `/workspaces/kprog-raw/abblabels/`; the candidate objects remain at `/workspaces/kprog-raw/amircrash/gen-candidate4/`. The next step is the coordinator's per-program census at master, including generated post-NseALb and post-RWetOk. Start from `/workspaces/kprog-raw/amircrash/requests4.tsv` and its gen-candidate4 generation records; the two requests loaded here retain these verdicts without reconfirmation loads.

A follow-up compiler-correctness task can compare post-5sOQk2's native P arithmetic with B6518/B6534, starting from its request.native.o and metadata.json paths in `requests.tsv`, `post-5sOQk2-refusal.txt`, and `kprog/arm64/trusted_specializer.py`. There is no blocker to landing the label option.
