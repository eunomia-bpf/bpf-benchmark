# amapidx1-sweep2

Verification of four remaining un-retested arm64 Tracee programs on landed `master` (`6cef4ede91`) in a real stock AArch64 KVM guest (`spark2`, kernel 6.19.6).

## Results (`/workspaces/kprog-raw/amapidx1-sweep2/verdicts-20261207T155137Z`)

| Request | Entry | Status | Stack | Processed insns | Notes |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-dAr0f5` | `vfs_write_magic_return` | **accepted** | `464` | `1,318,039` | Newly accepted |
| `arm64_qemu_corpus_19700101_000002_713901-post-leyAZW` | `tracepoint__sched__sched_process_exec` | **accepted** | `408` | `6,284,825` | Newly accepted |
| `arm64_qemu_corpus_19700101_000002_713901-post-LZV15h` | `sched_process_exec_event_submit_tail` | refused | `0` | `0` | `unreachable insn 6568` |
| `arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W` | `sched_process_exec_signal` | refused | `0` | `0` | `unreachable insn 18504` |

Net: +2 newly accepted arm64 Tracee programs (`post-dAr0f5`, `post-leyAZW`).
