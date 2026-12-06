# Tracee pathname writer inventory

Tracee `post-3EJcuD` named-request acceptance is 0/1 before and 0/1 after. This task completes the source-invariant branch: the user-space map updater supplies no pathname-termination premise, and the existing per-program format has no map-content premise. The retained refusal stays recorded. New generations, B comparisons, checker loads, and production changes are all zero. No application-wide census was run.

The inventory covers every `proc_info_map` insertion/replacement, direct `proc_info_t` field mutation, and deletion found in the vendored BPF source, plus the Tracee user-space updater in the existing upstream submodule. `writers.tsv` lists all eight mutation sites with file, line, function, and pathname effect. The reviewed lexical searches are retained in `source-matches.txt`, `field-matches.txt`, and `upstream-matches.txt`; alias uses and the pathname union were also inspected.

| Writer / mutation | Source | Pathname result |
| --- | --- | --- |
| Zeroed value insertion | `vendor/bpf/tracee/pkg/ebpf/c/common/context.h:72-86` | Zeroes all of `proc_info_t` before `BPF_NOEXIST`; an existing value remains unchanged. |
| Parent-to-child insertion | `vendor/bpf/tracee/pkg/ebpf/c/tracee.bpf.c:662-683` | Copies the parent's value; inherits its invariant. |
| Fork flag updates | `tracee.bpf.c:682-683` in that same directory | Changes `follow_in_scopes` and `new_proc`; preserves existing pathname bytes. |
| Exec flag and binary updates | `tracee.bpf.c:1435-1442` | Writes fields preceding the interpreter; preserves existing pathname bytes. |
| Interpreter pathname read | `tracee.bpf.c:4585-4602` | Uses `sizeof(pathname)` = 64. The completed string helper terminates a successful copy and clears its destination on error. |
| Interpreter identity updates | `tracee.bpf.c:4603-4605` | Writes fields following the pathname; preserves its bytes. |
| User-space map replacement | `vendor/repos/tracee/pkg/policy/ebpf.go:643-684` | Declares no interpreter field or pathname initialization; does not establish the premise. |
| Entry deletion | `tracee.bpf.c:1602-1614` | Removes the entry. |

The user-space `procInfo` type declares only `newProc`, `followPolicies`, `mntNS`, `binaryBytes[256]`, and `binNoMnt` (`ebpf.go:643-649`). Its literal initializes those fields (`673-679`), then `procInfoMap.Update` receives `unsafe.Pointer(&procInfo)` (`680`). The C map value includes the later `interpreter` field (`types.h:330-336`); the retained request has value size 368 and pathname bytes at offsets 280 through 343. The Go source initializes no corresponding pathname storage and supplies no statement that those bytes contain a NUL. Thus all writers cannot be proved to establish or preserve the proposed invariant. This is a source proof gap; no whole-application runtime overread or observed map-content value is asserted. `populateProcInfoMap` is called by policy `updateBPF` at `ebpf.go:798`, including its runtime policy-update path.

The BPF union assignment `common/filesystem.h:401` updates a local `file_info` returned by `get_file_info`, not a `proc_info_map` value. The reviewed source contains no assignment to `proc_info->interpreter.pathname_p`. The pathname helper's error clearing is visible at `vendor/linux-framework/kernel/trace/bpf_trace.c:251-268`; the native helper's terminating/clearing paths are at `vendor/bpf/native-helpers.h:237-257`.

There is also a format gap. `kprog/trusted_service.py:117,128-150` normalizes maps to name, value offset, five shape fields, and an inner-map template when applicable. It carries globals separately. `kprog/trusted_generation.py:64-88` declares those map dimensions. Neither location represents a pathname-content precondition. The request's globals are `TRACE_EVENT_FL_TRACEPOINT`, `TRACE_EVENT_FL_TRACEPOINT_BIT`, and `type_size_table`; none constrains existing `proc_info_map` values. Adding a content contract would require machinery beyond this task's allowed existing format. No narrower read bound was introduced.

The retained B at `579e48c3a1`, with generation ending and verifier source at `690735d7f1`, remains refused at B64313 after 3,482,258 processed instructions (stack 472+16). Read-only `vindex.py lookup` finds one matching load under key `d319ad65d19811794f1ec4b756ffef14e71e789929f416a39e0659b155418529`. P0x24ee adds 280 to the map-value pointer; P0x2503 bounds the index by 4095; P0x2510 reads a byte; P0x251b/P0x251e provide the NUL exit. The numeric load interval is [0,4094], whereas the 368-byte map has 88 bytes remaining at that offset. These are the retained instruction identities from cptracee27, carried in `evidence.json`. The earlier B at `13a7e84ca3` keeps its separate B59943 refusal.

`evidence.json` records the inspected repository and Tracee submodule commits, ten source SHA-256 hashes, and successful comparisons with those commits' tracked files. `source-excerpts.txt` preserves the reviewed lines. `lookup.json` and `vlog.txt` preserve the read-only retained-verdict evidence. Raw output lives at `/workspaces/kprog-raw/cptracee28/`. No changed B exists for `bsame.py`, a claim, or a load. No production worktree, background job, freeze opening, or landing was needed.

Exact next step: the coordinator records this request's retained source-contract refusal with the user-space updater and format-gap evidence, then assigns the next unresolved request. Further work on this loop depends on an applicable proved map-content premise. This task's required source decision is complete; no execution blocker or background PID remains.
