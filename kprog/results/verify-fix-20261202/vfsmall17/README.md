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
