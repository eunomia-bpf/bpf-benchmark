# Result and next dependency

Recorded the physical-entry source-interface obligation, producer boundaries,
prior-program mark-write contract, redirection dequeue/retry ordering and
test-run subset, with exact source ranges and hashes in evidence.json.
The four inherited P/B/context/log hash sets match; four read-only index
lookups retain refusal.

Counts for the named Tracee requests: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Production changes, generations and loads: zero. Other applications received
no work or census. No production commit or landing.

Blocker: the admitted physical-entry contract supplies no established
socket-provenance relation for bytes168..175 under P's guard, and the complete
guard-unreachability invariant across producers, earlier programs and
reinjection histories remains unproved. No concrete admitted-entry
counterexample was established.

Exact next step: resolve the source-interface obligation before any helper
typing candidate. State the admitted skb histories and prove
load_u32(ctx+88) not in {2,10}, or prove load_u64(ctx+168)==0 on every remaining
such entry, with closure under earlier cgroup programs, skb destination copies,
skmsg redirection, dequeue and retry. An alternative same-byte provenance
proof must account for allowed scalar mark writes. The ordinary public
context contract uses physical24 and does not prove a relation for physical168.

Start with this directory's README.md coverage table and evidence.json
(source_evidence and interface_obligation), then
../pside/pside11-analysis.md and ../pside/pside8-layouts.json.
Read kernel/bpf/cgroup.c:62 and :1561, net/core/filter.c:8871 and :9813,
include/linux/skmsg.h:588 and net/core/skmsg.c:695 and :1108 within
vendor/linux-framework. Preserve the four retained refusals while this
dependency remains unresolved. Source/entry ABI work is a separate step
from same-byte IR lowering and remains subject to the frozen-P contract.

No background jobs, pending PIDs or expected finish times.
The inspection-only pside16 worktree is dropped; raw evidence and lookups
remain at /workspaces/kprog-raw/pside16/.
