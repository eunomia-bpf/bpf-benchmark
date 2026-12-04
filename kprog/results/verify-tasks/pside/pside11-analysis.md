# Same-byte skb read and helper contract

The inspected kernel is 7647a62dea39f0515785a55c1afd64ba8b1456bf.
The entry ABI supplies the physical kernel sk_buff address. The linked
native products read u32 at88 and u64 at168, matching the retained
instruction evidence. The ordinary compiled source reads public family
at88 and public sk at168; stock context conversion instead reads the
physical sk pointer at24, and family through that pointer. These are
separate address expressions.

The four inherited candidate B preserve native bytes168..175 through
bpf_probe_read_kernel. Their P proof objects are byte-identical to the
retained physical-entry products. Canonical B comparisons differ. Each
B/context has exactly one indexed load; all four are refused at the
following bpf_sk_fullsock socket argument. The probe supplies a scalar,
matching those physical scalar fields. Its width is not a justification
for manufacturing socket provenance. The candidate's 93 added and two
removed production lines are saved, with no production landing.

The inspected bpf_prog_test_run_skb path clears the skb header, sets the
socket and packet fields, and converts only the allowed public test
fields. It leaves offset88 zero before P. Consequently P takes its first
return branch on these inputs; repeated calls make no further field
writes. The native program's test-run path and an ordinary stock-compiled
source program's family/sk path differ. This is a source-contract
observation, not a new performance measurement.

For normal attachments __cgroup_bpf_run_filter_skb installs skb->sk and
retains the offset88 union. Route-reference setters and list-pointer uses
do not supply a socket provenance fact for bytes168..175. The strparser
setter occurs after the stream-verdict program; the backlog clears redir
state before handling skb, and direct ingress queues a sk_msg. These
specific paths exclude the earlier strparser-setter-only argument. The
inspection has not established a complete lifetime invariant across all
admitted producers, reinjection paths and preceding attached programs.
The guard's satisfiability and whole-P class therefore remain open.

The 62-request inventory preserves all per-request instruction evidence.
Three Cilium requests retain their landed-source acceptance. The other59
remain pending whole-P classification. Four have the same-byte candidate
refusals above. The remaining55 retain their earlier observations; frame,
range, recovered-source-read and analysis-limit messages remain distinct
from an established native counterexample. The five Cilium repeated-load
DIV cases and the Ruby divisor case still require complete admitted input
and path evidence. No native fault was executed in this continuation.

The fixed-master census's historical acceptance for the two x86 cgroup
requests refers to the public-context B. The historical acceptance and
the later physical-context refusal both remain with their own B. The
physical-entry inventory counts below do not replace either record or
claim a new application census.
