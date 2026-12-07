# xmapidx1-sweep2: x86-64 Tracee and Tetragon singleton sweep on landed master

- Kernel / environment: stock x86-64 Linux KVM guest (`virtme-ng`)
- Raw artifacts:
  - `/workspaces/kprog-raw/xmapidx1-sweep2-ready/verdicts-20261207T143529Z/`
  - `/workspaces/kprog-raw/xmapidx1-sweep2-tet/verdicts-20261207T150149Z/`

## Newly accepted request (+1 Tracee x86-64)

| Request | App | Entry | Verdict | Stack | Processed insns | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `x86_kvm_corpus_20261201_143829_608812-post-jFjsww` | tracee | `sched_process_exec_event_submit_tail` | accepted | `424+0` | `11529969` | direct KVM load (`vindex` recorded) |

## Other evaluated requests in batch

- `post-2kO4j3` (`sys_dup_exit_tail`): `retained-index` (392+0 B)
- `post-6o79DM` (`uprobe_syscall_table_check`): refused (`B10792`, infinite loop detected, `41016` insns, `328+0` B)
- `post-7vL5se` (`trace_security_file_mprotect`): `layout-exceeded` (`chain=576`, `slots=195977`)
- `post-8wjan3` (`sys_exit_submit`): refused (`B8546`, `R4 max value is outside of the allowed memory range`, `20002` insns, `304+0` B)
- `post-ZnDwkv` (`syscall__accept4`): refused (`B6969`, `R5 min value is outside of the allowed memory range`, `37981` insns, `416+0` B)
- `post-fsr1yA` (`trace_security_socket_accept`): refused (`B4894`, `R5 min value is outside of the allowed memory range`, `32584` insns, `360+0` B)
- `post-fg2gAp` (`generic_retkprobe_event`): `layout-exceeded` (`chain=544`, `slots=181715`)
- `post-zoQSF2` (`execve_send`): refused (`B9086`, `R2 invalid mem access 'scalar'`, `301577` insns, `336+0` B)
