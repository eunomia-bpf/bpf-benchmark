# asweep2: AArch64 stock-kernel verification sweep (Cilium, Tracee, Tetragon)

- Source commit: `729cdf2fd48958d1ec64f84fdd4ea448a2c82f02`
- Target: 15 previously unaccepted AArch64 corpus requests regenerated with `ARCH=arm64` and loaded on the stock AArch64 guest kernel via `kprog/verify/run_guest_arm64.sh` with `/workspaces/kprog-raw/verify-arm64-20261202/inner` map shapes.
- Raw artifacts: `/workspaces/kprog-raw/asweep2/`
- Guest verdicts: `/workspaces/kprog-raw/asweep2/verdicts-20261207T130757Z/`

## Newly accepted AArch64 requests (+5)

| Request | App | Entry | Stack (B) | Processed insns | Verdict |
| --- | --- | --- | ---: | ---: | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy` | tracee | `lsm_file_open_test` | 208 | 33,168 | accepted |
| `arm64_qemu_corpus_19700101_000002_713901-post-99gl2T` | tracee | `trace_switch_task_namespaces` | 224 | 83,429 | accepted |
| `arm64_qemu_corpus_19700101_000003_297251-post-1gxeTl` | cilium | `tail_nodeport_rev_dnat_ipv4` | 176 | 60,225 | accepted |
| `arm64_qemu_corpus_19700101_000003_297251-post-FfwBF0` | cilium | `tail_nodeport_nat_ingress_ipv4` | 216 | 223,974 | accepted |
| `arm64_qemu_corpus_19700101_000003_297251-post-nEBXFW` | cilium | `tail_handle_ipv4_from_netdev` | 280 | 313,651 | accepted |

## Remaining refused / layout-exceeded in this sweep

- `post-t69qvy` (`trace_security_bprm_creds_for_exec`): refused `B3854` (`R1 pointer += pointer prohibited`, 280 B, 2,280 insns).
- `post-1VzzDW` (`trace_sys_exit`), `post-leyAZW` (`tracepoint__sched__sched_process_exec`), `post-vSeBHs` (`event_execve`): refused with `math between map_value pointer and register with unbounded min value is not allowed`.
- `post-Z9ztjU` (`execve_send`): refused `B3307` (`math between map_value pointer and 4294967168 is not allowed`, 280 B, 1,337 insns).
- `post-NKrkzP` (`trace_security_file_open`), `post-X3m69G` (`trace_vfs_utimes`): refused `invalid func unknown#-1`.
- `post-fSeJSO` (`generic_retkprobe_event`): refused `B561` (`R2 unbounded memory access`, 408 B, 104,772 insns).
- `post-JJoagQ` (`generic_retkprobe_filter_arg`): layout exceeded (`chain=800`, `slots=551,423`).
