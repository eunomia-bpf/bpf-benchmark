# Stack-base conversion in its type arm

The preceding new Katran B (`tags/`, source 3349ceb81a) is refused at B3019:
`r2 += r1`, with R2 zero and R1 `pkt_end`. Its BTF source record is the native
CMP_REG of RAX against R9. The native program compares a computed packet
address with its packet-end register.

A register holds a private stack offset when its simulator tag is STACK.
Reading its native numeric bits then adds the native entry stack base. Other
tags retain their current value. C if-conversion distributed that addition over
the tag join, including a zero-offset addition on the packet-end path.

The BPF addition now stays inside the existing STACK arm as one inline assembly
addition. The host expression and the existing predicates retain their meanings.
No check or refusal is added. The stock checker still applies its ordinary
pointer types and bounds. Design: kprog/docs/design.md compilation step 2,
faithful specialization to P, and the register/stack rule that type operations
materialize only in their handler's arm. The new per-program receipt follows
this source commit.

The Katran application contains one request. `counts.tsv`, `generation.json`,
`comparison.json` and `verifier-logs.tar` retain its new per-program check,
source identities, objects and stock-checker output. The preceding run is
vfsmall17/rotate and keeps its own source and verdict. The concurrent
vfscalar24 census provides the application/all-program continuation at HEAD;
its per-request source identities identify which B includes this change.
