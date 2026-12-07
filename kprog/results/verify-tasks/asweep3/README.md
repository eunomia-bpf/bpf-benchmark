# asweep3: AArch64 Tracee singleton verification sweep on landed master

- Source commit: `c5bffbd333f5e1844a14be7d1a2f78a8c1bf71f8`
- Target: 8 previously unaccepted AArch64 Tracee singletons regenerated with `ARCH=arm64` and loaded on the stock AArch64 guest kernel via `kprog/verify/run_guest_arm64.sh`.
- Raw artifacts: `/workspaces/kprog-raw/asweep3/`
- Guest verdicts: `/workspaces/kprog-raw/asweep3/verdicts-20261207T133238Z/`

## Newly accepted AArch64 requests (+1)

| Request | App | Entry | Stack (B) | Processed insns | Verdict |
| --- | --- | --- | ---: | ---: | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee | `trace_ret_sock_alloc_file` | 208 | 83,983 | accepted |

## Remaining refused in this sweep

- `post-7Qnv2s` (`trace_ret_dup`), `post-Fa3tiZ` (`trace_ret_process_vm_writev`), `post-XNsb6b` (`trace_ret_arch_prctl`), `post-hy9rXv` (`trace_ret_ptrace`): refused at `B9844` (`R2 pointer += pointer prohibited`, 360 B, 6,729 insns).
- `post-zxouP5` (`sys_exit_submit`): refused at `B19420` (`R2 pointer += pointer prohibited`, 360 B, 590 insns).
- `post-dAr0f5` (`vfs_write_magic_return`): refused at `B15935` (`value -9223372036854775544 makes map_value pointer be out of bounds`, 424 B, 4,496 insns).
