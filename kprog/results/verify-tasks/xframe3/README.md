# xframe3 helper memory effects

Generation source: `0d5cece0c5effbb0383c691b9e9e44fe699d232f` plus `candidate.patch` (3 production files, 145 additions and 22 deletions). Verification tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`; tree: `4bab618b8750593eaf1f2ca06a03853834558849`. Raw run: `/workspaces/kprog-raw/xframe3/`. The saved candidate follows `kprog/docs/design.md`: "simulator 在编译期针对这份数据做特化。"

The candidate extends the saved auxiliary-cell coloring analysis with helper pointer arguments from their prototypes, known copy source and destination lengths, pointer-only kernel-function effects, and explicit handling for external and code-address aliases. Unknown pointer ranges retain all-cell conflicts. Production changes remain saved because the changed program retains its frame refusal.

| Application | Named | Before accepted | Before refused | Before generation errors | Fresh generated | Fresh accepted | Fresh refused | Pending |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tetragon | 51 | 0 | 50 | 1 | 0 | 0 | 0 | 51 |
| tracee | 9 | 0 | 9 | 0 | 1 | 0 | 1 | 8 |
| Total | 60 | 0 | 59 | 1 | 1 | 0 | 1 | 59 |

`post-039emL`: baseline and fresh B both first refuse B1, `invalid write to stack R10 off=-552 size=8`, processed 2 instructions. Fresh generation took 51.2 seconds; generation and guest harness each exited 0. The stock-loader JSON records refused. The fresh B was loaded once, using retained application inner-map shapes. Master acceptance counts are unchanged; the other 59 requests remain pending for this candidate. No timing run was performed.

The layout-only diagnosis retains 29 logical words and 29 physical cells over 3589 CFG nodes. Unknown-read nodes decrease from 98 in xframe2 to 49: 41 `bpf_map_lookup_elem`, 2 `bpf_map_update_elem`, 1 `bpf_map_delete_elem`, 2 `bpf_probe_read_user_str`, and 3 indirect calls. At the first lookup (request-local PC 0x2e), the key is a known private-stack offset -264; the helper-region analysis has no key length and conservatively records an unknown region. `layout.json` records the helper distribution and first twelve sites. The refusal excerpt includes the register state and complete two-instruction path to B1.

Python syntax, whitespace checks, and four focused coloring checks passed. The task worktree was saved to `/workspaces/kprog-raw/worktrees-saved/kprog-xframe3-20261203T064833Z/` and removed. No production commit was landed.

Next: create the next task worktree and apply `candidate.patch`. Start from `kprog/x86/micro-prog/x86_abi.py`, `kprog/x86/micro-prog/generate_micro_sim_proofs.py`, `layout.json`, `inspect-layout.py`, and the request metadata named by `/workspaces/kprog-raw/xframe3/requests.tsv`. Trace the map-key/value shape and the actual auxiliary-cell accesses of map helpers. Supply the available P-side access lengths and read/write effects to liveness while retaining all coverage for genuinely unknown ranges. Run layout-only diagnosis first; generate and load a newly changed `post-039emL` once when the frame improves. The remaining cohort is `/workspaces/kprog-raw/xframe/requests.tsv`.
