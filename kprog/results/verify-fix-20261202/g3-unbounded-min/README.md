# Group 3 "math between map_value pointer and register with unbounded min value" (39 programs), 2026-12-02

Tool: kprog/verify (gen.py on host, verify_guest.py in an x86 guest on the kprog kernel, inner shapes from inner_shapes.py), B generated at commit 0364ec053b plus the working tree of that moment.

Findings (two B-side causes, no P-side):
1. Tetragon `generic_kprobe_filter_arg` (and the programs sharing it): P stores the masked index (`and eax,0x3ff`) with `mov [rsp],rax`, reloads it with `mov rax,[rsp]` and adds it to the filter_map pointer. B kept pointers in ghost cells but scalars only in the arena (map-value bytes, unknown), so the bound was lost on the reload. Now every 64-bit register store to a stack word has a cell; a scalar keeps its range (tag SPILLED_SCALAR).
2. Tracee `uprobe__features_fallback_*`, Tetragon `generic_kprobe_actions`, `generic_retkprobe_actions/filter_arg/event`: the stack-bits conversion `(from - arena) + native_base` was reassociated by the backend into `native_base - arena` and executed before the tag test (scalar minus map pointer). packet_bounds_ir.cpp now anchors every 64-bit subtraction whose subtrahend is pointer-derived on its CFG path.

Counts (this group, 39 requests, run's B at HEAD before -> after):
| App | before | after |
|---|---|---|
| Tetragon | 36 "unbounded min value" | 0; 36 stop at "R1/R6 invalid mem access 'scalar'" (group 1) |
| Tracee | 3 "unbounded min value" | 0; 3 stop at "R1 invalid mem access 'scalar'" (group 1) |

Regression check: the 86 non-OTel requests accepted at HEAD (Tracee 17, Tetragon 17, BCC 19, Cilium 33), regenerated with the new generator: 86 accepted, same requests.
Files: `requests-group.tsv`, `after-39.tsv` (app, request, entry, status, first error line after the last verified instruction).
Raw B objects and verdict logs: /workspaces/kprog-raw/verify-fix-20261202/g3/ (gen4, vgrp, vacc).
Not run: OTel, Katran (x86 B changed for them too; not part of this group); the full 388.
