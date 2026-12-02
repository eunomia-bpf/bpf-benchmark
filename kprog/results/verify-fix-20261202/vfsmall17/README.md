# Auxiliary stack representation results, 2026-12-02

The scalar-cell and auxiliary-lifetime candidate generated all six requested
programs. Each new B was submitted once through kprog/verify to the stock
checker, with the real recorded map shapes. The window restored all five
source files and rebuilt packet-bounds before releasing the generator lock.

| Program | Maximum direct B stack offset, bytes | First refusal |
|---|---:|---|
| kernel_write_magic_return | 816 | stack write -544, size 4 |
| vfs_write_magic_return | 816 | stack write -544, size 4 |
| vfs_writev_magic_return | 944 | stack write -536, size 8 |
| trace_security_socket_accept | 920 | stack write -528, size 8 |
| cgroup_bpf_run_filter_skb | 216 | scalar read, R4, B85 |
| event_execve | 3544 | stack write -520, size 8 |

The native raw reads through the legacy bpf_get_current_task scalar return
remain recorded in vfsmall12/native-sites.json and helper-contract.json.
Those P-side operations and the five remaining B frame refusals are separate
items. The 216-byte B reaches that scalar read without a frame refusal.

scalar-lifetime/ retains the applied candidate, the source parent, binary
hashes, verification-tool commit, six object identities, frame measurements,
per-program verdicts and complete checker logs. Raw outputs remain at
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall16/scalar-lifetime.
counts.tsv retains vfsmall13's complete 388-program census: 95 accepted.
Both columns retain that census after this restored trial.

The inherited branch-free rotate and loop-layout B returned ENOSPC with the
16 MiB loader log. Its retained summary reports 2,162,871 processed instructions,
16 bytes of stack, 75,571 total states and 10,096 peak states. Its host oracle
passed 20,320 cases. rotate-enospc/ preserves this attempt and its restored patch.
The verification utility's separate log-capacity change and 388-control comparison
are recorded in log-capacity/, including the committed tool version.
