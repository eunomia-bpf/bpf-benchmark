# Parser memory-permission and callback-binding audit

Tracee named-request acceptance remains x86 0/2 to 0/2 and arm64 0/2 to 0/2.
The producer-family ledger remains 6 proved, 9 open, 0 failing. The assigned
permission-role and callback-binding audit reaches a source-to-runtime
proof boundary; 88-parser remains open. The four earlier verdicts remain
with their retained B and generation commits.

The boot-bound candidate inventory has 164 raw-void signature rows across
both architectures and all three scopes, representing 32 unique functions.
Every signature has an implementation location. Parameter annotations,
size-paired memory signatures, descriptor arguments, callback arguments,
implicit auxiliary arguments and candidate flags are recorded separately.
The complete builtin candidate groups additionally contain 22
callback-signature rows, representing four functions: task-work signal and
resume, workqueue callback registration and tree comparison.

The checker dispatch at kernel/bpf/verifier.c:12656-12759 selects context,
annotated object, descriptor and typed-object roles before the generic
memory fallback. Fixed-size and size-paired memory arguments use the gates
at 8477-8531 and 13729-13769. Sleepable admission is checked at 14152-14165.
A signature or a generic range check supplies no universal header-alias or
nonpublication invariant. The raw evidence joins the six size-paired
function signatures to their local implementation effects: string copy,
descriptor slice, formatted stream arguments and cpumask source bytes.
These local effects require composition with actual argument states.

The psock initializer binds parse_msg, rcv_msg and read_sock_done at
net/core/skmsg.c:1185-1188; the last callback returns its error unchanged
at 1138-1140. TCP supplies read_sock at 1195-1197. strp_init fills the
lock, unlock and abort defaults at net/strparser/strparser.c:473-479.
The parser program is selected dynamically from psock state at
skmsg.c:1150-1153; the abort default dispatches sk_error_report at
strparser.c:53. These assignments establish the local callback bindings.

Three kernel facts remain missing from the retained boot records:

1. Program bodies and attachment bindings for the relevant psock parser,
   verdict and observation programs, with their actual argument states.
2. Active and inherited socket callback bindings, socket operations and
   module BTF/kfunc registrations, including applicable admission filters.
3. An identity/lifetime and publication argument for every independent
   reference to the same header during the parser-bit interval.

The four request contexts describe load parameters and map/global shapes;
they contain no runtime binding inventory. Builtin candidate tables and
selected executable bodies do not supply that inventory. The predecessor's
parser bookkeeping reset and skb-descriptor data routes compose as local
properties; they do not establish the third fact. A later runtime snapshot
alone cannot establish the state of a historical retained boot.

All sixteen retained P/B/context/log digests match. Nine additional complete
arm64 ELF function bodies match their boot Image bytes, including the
argument dispatch, memory gates, parser initializer and abort default.
This byte comparison binds the inspected executable bodies; it supplies no
complete source-build or runtime-state identity claim.

The committed evidence retains P's offset-168 read and each B refusal:
x86 B67 and arm64 B106 have scalar R1 at bpf_sk_fullsock. No new socket
pointer fact or admitted semantic failing history is asserted. Production
changes, generations, loads and claims are zero. The unchanged task
worktree was saved and removed. No background jobs remain.

Raw evidence and reproducible collectors are under
/workspaces/kprog-raw/pside35/: audit.py, supplement.py, evidence.json and
summary.json. Run collectors in that order; they inspect retained artifacts
and source only. The committed evidence.json records their digests,
retained artifacts, source ranges and exact missing-fact obligations.
