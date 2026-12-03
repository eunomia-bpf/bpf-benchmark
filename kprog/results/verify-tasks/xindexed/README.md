# Tracee native indexed-read investigation

Source: `e9d0bfd40b5b840144b41f04541f06d8fba139a6` with the indexed-read
candidate recorded by `36c83f2e9a`. The candidate passed its ten static
control cases. Each named program produced a new B and received one stock
verifier load through `kprog/verify`. The verification source was
`90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`; the worktree and guest
`verify_guest.py` hashes match. Six setup generation errors identify the
missing sparse-checkout dependencies in `evidence.json`.

| Application | Program | Before | New B | Before frame bytes | New B frame bytes |
|---|---|---|---|---:|---:|
| Tracee | trace_security_socket_accept | refused | refused | 544 | 552 |
| Tracee | cgroup_bpf_run_filter_skb | refused | refused | 320 | 296 |

Before: generator `5703027559`, run directory
`/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall20/readset`.
New B: source and candidate above, run directory
`/workspaces/kprog-raw/xindexed/indexed3`.
Named-program accepted count: Tracee 0/2 to 0/2.
The retained full-application census at `5703027559` is 17/167; the
coordinator maintains the current full-application census. This task
performed two verifier loads and zero full-application runs.

Both programs have zero unknown stack reads and zero indexed-range stack
reads in the current native ABI analysis. The indexed-read candidate was
saved by `wt.sh drop xindexed`. This receipt changes zero production lines.

For `trace_security_socket_accept`, native PC `0x166` calls legacy
`bpf_get_current_task`; `0x16e` adds 44; `0x172` and `0x175` test the sign;
`0x177` directly reads four bytes. The stock helper prototype returns
`RET_INTEGER` (`kernel/trace/bpf_trace.c:760-764`). The native access thus
requires dereferencing a scalar address. The sign test establishes no
readable-object type or bounds. The new B is refused earlier at instruction
153, a stack write at -520; this observed stack refusal and the independent
P-side scalar read are recorded separately.

For `cgroup_bpf_run_filter_skb`, native PC `0x11` reads kprobe context+112
into r13; `0x57` computes r13+16; `0x60` and `0x63` test the sign; `0x69`
directly reads two bytes. The kprobe context-access rule supplies no pointer
type for that register value (`kernel/trace/bpf_trace.c:1342-1367`). New B
instruction 149 performs the corresponding two-byte read and the stock
verifier reports `R4 invalid mem access 'scalar'`.

`evidence.json` records the submitted P hashes, byte-for-byte correspondence
of the relevant P/proof instructions, helper relocation, kernel source
windows, generated B hashes, frame sizes and verifier tails.
`logs.tar.gz` retains the complete new verifier logs and generation receipts.
Raw disassemblies and generation attempts live under
`/workspaces/kprog-raw/xindexed/`.

The task satisfies its P-side recording completion condition for both
programs. Their next step requires an authorized P-side access change under
the x86 P freeze. The faithful-specialization contract in
`kprog/docs/design.md:104-107,134-137` supplies the design boundary.
