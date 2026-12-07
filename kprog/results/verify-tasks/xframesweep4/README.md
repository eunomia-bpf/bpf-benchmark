# xframesweep4: x86-64 Tracee singleton verification sweep on landed master

- Source commit: `6f5979a76e` (recorded at `9f142b9d0e3450090676984ad6cc7a8ae76734c1`)
- Target: 12 previously unaccepted x86-64 Tracee singletons regenerated on landed master and loaded on the stock x86-64 KVM guest kernel via `kprog/verify/run_guest_x86.sh`.
- Raw artifacts: `/workspaces/kprog-raw/xframesweep4/`
- Guest verdicts: `/workspaces/kprog-raw/xframesweep4/ready4/verdicts-20261207T120422Z/` and `/workspaces/kprog-raw/xframesweep4/ready5/verdicts-20261207T125429Z/`

## Newly accepted x86-64 requests (+2)

| Request | App | Entry | Stack (B) | Processed insns | Verdict |
| --- | --- | --- | ---: | ---: | --- |
| `x86_kvm_corpus_20261201_143829_608812-post-Nsh81l` | tracee | `kernel_write_magic_enter` | 8+0 | 106 | accepted (direct KVM) |
| `x86_kvm_corpus_20261201_143829_608812-post-vRoyVr` | tracee | `vfs_write_magic_enter` | 8+0 | 106 | accepted (`vindex` match to `post-Nsh81l`) |

## Notes on remaining rows in this sweep

- `post-JnbpzZ` (`tracepoint__sched__sched_process_exec`): subsequently accepted in `xcopytag1` (`32ce72cb86`, receipt `86d8fb8d32`).
- `post-GZE1UT` (`trace_ret_process_vm_writev`), `post-ei9IjK` (`trace_ret_ptrace`): refused at `B11057` (`task_info_map` 48-byte vs 110-byte `.rodata` type-size table copy loop).
- `post-BGAWas`: refused at `B4319` (`R2 unbounded memory access`, 376 B).
- `post-ymB6y0` (`trace_security_socket_setsockopt`): refused at `B4541` (`R5 min value is outside of the allowed memory range`, 392 B, 32,534 insns).
- `post-MtIuQx`, `post-NJvQpp`, `post-cFmuAG`: layout exceeded (`chain=568..576`).

## Correction (coordinator, 2026-12-07T14:5xZ, review 20261207T1355Z Part A)
- The xcopytag1 production commit is 32ce72cb86; 1e4842874c is the xframe190 result commit.
