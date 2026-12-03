# xframe4 map-access lengths

The layout-only candidate passes outer-map key and value sizes from request metadata to the x86 helper memory-effect analysis. Map identities survive register copies, private-stack spills and joins; joined shapes use the maximum sizes. Map lookup, update and delete keys are read-only regions; update values are read-only regions. Unknown identities and ranges retain all-cell conflicts.

Source base: b24be55200774f3bfff704c79176df4ab20eba54 plus candidate.patch (4 production files, 175 additions and 25 deletions, including the xframe3 candidate). The design sentence is kprog/docs/design.md: "simulator 在编译期针对这份数据做特化。" No production change landed. Verification tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9; tree 4bab618b8750593eaf1f2ca06a03853834558849. This step generated no new B and performed no stock-verifier load.

| Application | Named | Before accepted | Before refused | Before generation errors | After accepted on master | After refused on master | After generation errors on master | Fresh loads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tetragon | 51 | 0 | 50 | 1 | 0 | 50 | 1 | 0 |
| tracee | 9 | 0 | 9 | 0 | 0 | 9 | 0 | 0 |

Counts are retained census outcomes; this layout step leaves master unchanged. All 60 requests remain pending for a frame-reducing candidate. The one-request requests.tsv selects post-039emL; the full cohort remains /workspaces/kprog-raw/xframe/requests.tsv.

For post-039emL, unknown-read nodes decrease from xframe3's 49 to 15. Logical words and physical cells remain 29 and 29 across 3589 CFG nodes. The remaining sites are ten map lookups using the result of a map-in-map lookup, two bpf_probe_read_user_str calls, and three indexed byte reads. details.json retains incoming register aliases and nearby instructions for each site; inspect-layout.py performs layout analysis without compiling B.

At request-local PC 0x32c, RDI comes from the previous lookup's RAX and is recorded as external without a map shape; RSI is private-stack offset -360. The same result-shape loss affects the other nine map lookups. The request metadata records the outer maps; the retained inner templates are /workspaces/kprog-raw/verify-baseline-20261202/inner/x86_kvm_corpus_20261201_143829_608812-post-039emL.json. Their keys range from 4 to 260 bytes, so the outer key sizes cannot substitute for these inner sizes.

The retained xframe3 verifier log (summarized with coordinator/tools/vlog.py) records post-039emL refused at B1: invalid write to stack R10 off=-552 size=8, processed 2 instructions. Its register/path excerpt is kprog/results/verify-tasks/xframe3/refusal-excerpt.txt. This is the predecessor outcome, not a new load.

Python syntax, git diff --check and the four coloring checks passed. Raw files: /workspaces/kprog-raw/xframe4/. The worktree was dropped and the candidate was saved before this receipt.

Next step: create a new task worktree and apply candidate.patch. Start with x86_abi.py, generate_micro_sim_proofs.py, trusted_specializer.py, inspect-layout.py and details.json. Carry the application's actual inner-map templates through the generator metadata and propagate the returned inner-map shape at lookup, retaining conservative unknown effects. Recompute layout; inspect the three indexed-read and two string-helper alias sites if they still force all-cell conflicts. Once physical storage improves to a frame of at most 512 bytes, newly generate and load post-039emL once, followed by the remaining cohort. The blocker is unchanged 29-cell allocation; there is no external runtime blocker.
