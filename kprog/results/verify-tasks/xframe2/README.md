# xframe2 auxiliary-cell coloring candidate

Generation source: `2c9d2c9dc3a568742cf4d827bb38084b6af121cb` plus `candidate.patch` (3 production files, 112 additions and 13 deletions). Verification tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Raw run: `/workspaces/kprog-raw/xframe2/`. The candidate follows `kprog/docs/design.md`: "simulator 在编译期针对这份数据做特化。"

The candidate ports native auxiliary-cell interference analysis from arm64 to x86, emits shared physical cells for disjoint lifetimes, and invalidates tags while preserving shared representatives and architectural bytes. Unknown aliases retain all conflicts. The source change is saved rather than landed.

| Application | Named | Before accepted | Before refused | Before generation errors | Fresh generated | Fresh accepted | Fresh refused | Pending |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tetragon | 51 | 0 | 50 | 1 | 0 | 0 | 0 | 51 |
| tracee | 9 | 0 | 9 | 0 | 1 | 0 | 1 | 8 |
| Total | 60 | 0 | 59 | 1 | 1 | 0 | 1 | 59 |

`post-039emL`: retained baseline refused at B1, `invalid write to stack R10 off=-552 size=8`, 2 processed instructions. Fresh B has the same first refusal at B1 and 2 processed instructions. Generation completed in 47.7 seconds. The stock-loader JSON records `refused`; the guest harness exit is 0. The first guest launch reached no verifier because its output directory did not exist; after creating that directory the fresh B was loaded once with retained application inner-map shapes.

The layout-only diagnosis parses the retained proof object and renders source in memory; it performs no compilation or verifier load. It records 29 logical words and 29 physical cells, 3589 CFG nodes, and 98 unknown-read nodes. The initial helper handling considers all five argument registers, including unused ones, as possible stack inputs. Unknown reads make all retained cells conflict. `layout.json` gives the first 12 request-local PCs and instructions.

Python syntax and diff whitespace checks passed. Four focused coloring checks passed: disjoint lifetimes share a cell; overlapping lifetimes, unknown aliases, and dead writes crossing live values retain distinct cells. No performance run was performed. Application totals on master are unchanged by this candidate; 59 named programs await fresh generation/loading.

Next: start a new task worktree and apply `candidate.patch`. In `kprog/x86/micro-prog/x86_abi.py`, use actual helper pointer parameters from `helper_prototypes()` and bounded source ranges from `HELPER_COPY_SOURCES`/`HELPER_FULL_WRITES` when recording auxiliary reads and writes; preserve full coverage for actual unknown pointer aliases. Restrict kernel-function effects to their pointer arguments. Treat non-stack code/return-address aliases explicitly before offset arithmetic. Repeat the layout-only diagnosis first, then generate a changed B for `post-039emL` and load it once. Continue with the other 59 requests when the candidate makes progress. Start from `/workspaces/kprog-raw/xframe/requests.tsv`, this candidate, `layout.py`, and `layout.json`.
