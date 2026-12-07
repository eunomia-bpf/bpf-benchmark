# asweep1: AArch64 stock-kernel verification sweep on landed master

- Source commit: `5af0cf46ca3d2623ae115ad683b225731932148b`
- Target: 10 previously unaccepted AArch64 corpus requests (Tetragon, Tracee, Cilium) regenerated with `ARCH=arm64` and loaded on the stock AArch64 guest kernel via `kprog/verify/run_guest_arm64.sh`.
- Raw artifacts: `/workspaces/kprog-raw/asweep1/`
- Guest verdicts: `/workspaces/kprog-raw/asweep1/verdicts-20261207T122659Z/`

## Newly accepted AArch64 requests (+5)

| Request | App | Entry | Stack (B) | Processed insns | Verdict |
| --- | --- | --- | ---: | ---: | --- |
| `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi` | tetragon | `event_exit_disassociate_ctty` | 64 | 807 | accepted |
| `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn` | tetragon | `tg_kp_bprm_committing_creds` | 128 | 2,482 | accepted |
| `arm64_qemu_corpus_19700101_000003_665543-post-pZNANR` | tetragon | `execve_rate` | 72 | 2,700 | accepted |
| `arm64_qemu_corpus_19700101_000003_665543-post-tLHZKn` | tetragon | `event_exit_acct_process` | 64 | 797 | accepted |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium | `tail_ipv4_ct_egress` / `post-L40QZp` | 288 | 283,236 | accepted |

## Remaining refused and carried to asweep2 in this sweep

- `post-L0IGP2` (`generic_kprobe_actions`): refused at `B7482` (`R1 pointer += pointer prohibited`, 384 B, 17,526 insns) — tag slot `fp-16` scrubbed to `0000mmmm` by 32-bit packing on `r10-12`.
- `post-vA39Fl` (`generic_retkprobe_actions`): refused at `B3492` (`R5 pointer arithmetic with >>= operator prohibited`, 384 B, 19,243 insns) — same 32-bit tag slot packing on `fp-8`.
- `post-JtM20y` (`cil_from_netdev`): refused at `B880` (`R2 offset is outside of the packet`, 208 B, 1,461 insns).
- `post-p6yvsV` (`tail_no_service_ipv4`): refused at `B934` (`R1 offset is outside of the packet`, 136 B, 904 insns).
- `post-72bGZy` (`lsm_file_open_test`): generated (208 B); carried to `asweep2` with `/workspaces/kprog-raw/verify-arm64-20261202/inner` map shapes.
