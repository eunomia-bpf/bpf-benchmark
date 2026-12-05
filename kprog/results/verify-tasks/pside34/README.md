# Parser header and descriptor audit

Tracee named-request acceptance remains x86 0/2 to 0/2 and arm64 0/2 to 0/2.
The producer-family ledger remains 6 proved, 9 open, 0 failing. This step
records source-local arguments and boot-body comparisons; 88-parser remains
open. The four retained refusals and all sixteen P/B/context/log digests are
unchanged. Production changes, generations, loads and claims are zero.

The parser interior reference has one dereference, the append at
`net/strparser/strparser.c:203`. On a receive callback handoff, `skb_head` is
cleared at 296. A subsequent invocation initializes a new head at 182-185,
including clearing `skb_nextp`, before the append can use that location.
When a head already exists, 129-165 initializes the append location when
needed. `strp_unpause` and `strp_check_rcv` enqueue work; 377-386 and 401-416
record the data-ready/worker socket synchronization. This is an argument
about this bookkeeping reference, rather than all independent references.

For a valid skb-kind descriptor, the audited dynptr paths route reads and
writes to packet bytes. `kernel/bpf/helpers.c:1905-1906` and 1963-1965 select
packet load/store operations; 2017-2023 excludes skb-kind from dynptr_data;
2828-2832 selects packet-data slices; slice_rdwr delegates to slice. Clone
copies the descriptor. Copy and memset use slices or dynptr read/write.
These local effects leave descriptor permission/lifetime and independent
same-header references as distinct obligations.

The boot Image and retained arm64 ELF have matching complete symbol-body
bytes for 21 newly inspected functions, including the parser callbacks,
dynptr operations and memory-argument gates. `do_strp_work` has no separate
sized symbol; the enclosing `strp_work` body matches. This byte comparison
binds those ELF bodies to the Image and does not establish the complete
historical source checkout. The predecessor's boot-bound candidate groups
are used unchanged. Raw void-pointer argument candidates number 21 for
SK_SKB, 32 for tracing and 29 for cgroup on each architecture; parameter
roles, permission checks and effects still need composition.

The direct nonallocated-BTF-object write rule alone does not settle the
separate generic-memory argument handling. The retained request contexts
also contain no complete module or callback-binding inventory. The audit
therefore establishes neither a complete exclusion nor an admitted failing
history for 88-parser. No socket type fact follows.

`evidence.json` contains digests, source ranges, body comparisons and the
continuation. Full source excerpts and the reproducible collector are at
`/workspaces/kprog-raw/pside34/evidence.json` and `audit.py`. No jobs remain.
The unchanged pside33 worktree was saved and removed with the worktree helper.
