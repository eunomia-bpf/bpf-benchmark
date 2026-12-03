# Saved-pointer candidate P-side checkpoint

Inspection master: `3e3d6975e4d0d4bbf10c0c18ec97a73e21a17561`. Worktree base: `4822711dbe`.
Production changes: 0 lines. New B generations: 0. New verifier loads: 0.

| Application | Selected requests | Accepted before | Accepted after inspection |
|---|---:|---:|---:|
| Tracee | 2 | 0 | 0 |

OTel, Tetragon, BCC, Cilium and Katran have zero selected requests.
Full application counts remain with the coordinator census.

| Request | Original P direct read | Linked proof P direct read | Retained B source mapping | Linked proof P reload | Retained verdict |
|---|---|---|---|---|---|
| post-9DzzgJ | 0x765f | 0x55f | B4460-B4470, line 952 | 0xbd8 | refused at B27202, processed 8698 |
| post-AbkoOn | 0x7751 | 0x551 | B4243-B4253, line 919 | 0xc6f | refused at B22529, processed 8729 |

The original-object addresses 0x765f and 0x7751 map to proof-object
addresses 0x55f and 0x551. Both proof PCs occur on the retained verifier
paths before the saved-pointer reloads. The previous checkpoint's comparison
placed original-object PCs beside proof-object PCs; this receipt supplies
their correspondence.

Both direct reads use an address formed from ordinary map bytes plus 0xd70.
The retained native-evidence windows match the proof bytes exactly; native
object and metadata SHA-256 values also match their retained records.
The source mappings use DWARF version 5 zero-based file indices and the
previous checkpoint's rendered source. Each saved-pointer reload mapping
matches the previous candidate correspondence. Mapping ranges identify
retained instruction locations, rather than a new verifier load.

The selected programs therefore retain a P-side direct-read cause before
their later saved-pointer reload. P is frozen. The later stack
representation question remains a separate open diagnosis.

The retained first-refusal message for each request is
`R2 invalid mem access 'scalar'`. Generation commit:
`c44616c3546439a569a4f9fc50bf92744dd3d2c9`.
The retained loads used verify commit
`7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verify_guest.py SHA-256:
`8c78220f6301f928e987fa7fde24854c12131b6a581461e3222a03eb0d65cd56`.
Per-program hashes, source PCs and mapped B indices are in diagnosis.json.
The inspection archive contains the mapping script and retained path records.

## Exact next step

Coordinator: record the P-side cause for post-9DzzgJ and post-AbkoOn and
select the next compiler-correctness problem. If the later stack metadata
question is pursued independently, start with
/workspaces/kprog-raw/xstackrep/xstackrep3/post-9DzzgJ-stack-provenance.json,
/workspaces/kprog-raw/xstackrep/xstackrep3/post-AbkoOn-stack-provenance.json,
and /workspaces/kprog-raw/xstackrep/xstackrep4/admission-audit.json.
Trace saved cell 120 or 128 from P0x1e0 or P0x1e5 through the executed
save/tag operations in kprog/x86/x86_sim_local_bpf.h. The preceding P-side
reads remain recorded.

This step completes the two candidates' earlier-P-read audit.
Raw output: /workspaces/kprog-raw/xstackrep/xstackrep4/.
