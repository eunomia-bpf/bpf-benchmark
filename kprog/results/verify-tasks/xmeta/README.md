# Destination metadata continuation

This step audits the retained per-program generations and loads from
/workspaces/kprog-raw/xmeta/. It performs zero new generations, zero loads
and zero timing runs. The inherited generator worktree is based on
694de620c9bb314224566dbc63c79e61fa249477; the recorded verification-tool
commit is 7af777daa2130dff6b77289e410a0e3e1cdbb473.

| Application and scope | Requests | Accepted current | Accepted candidate v1 | Accepted candidate v2 |
|---|---:|---:|---:|---:|
| Tracee, identified destination pair | 2 | 0 | 0 | 0 of 1 loaded |

Candidate v2 has a retained load for one request. The full-application
count remains the coordinator census's responsibility.

| Request | Current first refusal | Candidate v1 first refusal | Candidate v2 first refusal |
|---|---|---|---|
| post-GGEWu5 | scalar helper destination, B43817, processed 25451 | scalar helper destination, B43556, processed 25377 | scalar helper destination, B43532, processed 25376 |
| post-iXPAA7 | scalar store destination, B55177, processed 75188 | scalar store destination, B51365, processed 78391 | no retained load |

programs.tsv retains the exact first diagnostic for each load.
evidence.json records B and log hashes, generation receipts, source diffs
and tool identities. logs.tar.gz retains all five logs and diagnostic
artifacts. Each candidate record is retained separately.

## Diagnosis completed in this step

The candidate v2 failure for post-GGEWu5 still obtains its destination
from native stack+0 at P proof PC 0x3174 and advances it by 60 at 0x3178.
The retained B def-use chain reaches an ordinary data load, so the
destination has scalar type at B43532.

A line-table mapping of the retained verifier path locates native stores
0x2dc2 (B139797), 0x2e94 (B141179) and 0x3128 (B27470) before that reload.
The retained LLVM analysis lists cell-zero metadata clears at each site.
X86_SIM_L_STORE_ADDR_TAGGED_OFFSET clears all saved stack facts for a
scalar-tagged destination, while a stack-tagged destination erases its
written range. This establishes the next investigation sites; it does
not establish which conditional clear executes first on every path.
The preceding calls at 0x2d7c and 0x2e56 already use the range-aware
write wrapper in candidate v2, and 0x310c uses a read-only result wrapper.

The separate P-side reads remain recorded by xptrdiff: post-GGEWu5
at linked P 0x319b (submitted P 0x3145), and post-iXPAA7 at P 0xb8.
Their presence does not close these outstanding B destination failures.

The inherited request manifest contains two unique requests. The current
xargtype receipt instead lists post-BGAWas, post-lMhRCh, post-oQtfDS and
post-ymB6y0, all already classified as P-side direct-read refusals. It
does not identify an additional helper/store destination pair.

## Handoff

The candidate has no demonstrated acceptance gain and is saved by
wt.sh drop xmeta; no production change lands. Production and test lines
changed: zero. The receipt is committed after the drop with the shared
private-index helper.

Next: restore the saved candidate into a fresh task worktree and trace
post-GGEWu5's destination tag at P 0x2dc2, then 0x2e94 and 0x3128 against
the saved executed path and cell-zero stores. Identify the first executed
metadata erasure and preserve only facts justified by the native write's
alias and range semantics. Generate changed B once for the two identified
requests. The additional pair needs explicit request IDs.


## xmeta3 eligibility checkpoint

Inspection starts from master 0bfc69a8e9. The eligible destination request
list is empty. This step performs zero generations, zero loads and zero
timing runs. The retained named Tracee count is 0/6 before and 0/6 after
this audit; these six requests comprise the inherited pair and all four
requests identified by xargtype. Full-application counts remain with the
coordinator census.

For post-GGEWu5, P0x166 produces an integer helper result, P0x16e adds 44,
and P0x177 directly reads four bytes through that numeric address. P0x175
branches around the read on a nonnegative address; the sign predicate
supplies no readable-object type. A unique 32-byte window in the retained
proof matches the submitted native function at the same PCs. This P read
precedes the destination call at P0x3191. The earlier receipt's independent
P0x319b read follows that call and is retained as a separate observation.
The first retained B refusal remains the destination at B43532 in v2,
processed 25376; this audit does not relabel that B refusal as a P read.

For post-iXPAA7, the recorded P0xb8 scalar-address read precedes the
store at P0x1e5c. Its retained v1 B refusal remains a scalar store
destination at B51365, processed 78391. The exact metadata erasure sites
in both programs remain recorded compiler follow-ups.

The four xargtype requests (post-BGAWas, post-lMhRCh, post-oQtfDS,
post-ymB6y0) already have P-side direct-read first refusals at B92049,
B60707, B21757 and B102764 respectively. That receipt identifies no
additional helper/store destination pair.

The baseline census contains nine scalar-store first refusals. Existing
xscalar instruction correspondence classifies eight as P-side cases and
post-pealie as a resolved divisor-range case. Their request IDs, causes,
input identities and receipt references are retained in
xmeta3-eligibility.json. The scalar helper-argument baseline entries are
the four xargtype cases plus the separately classified context-argument
case. The audit establishes no additional destination-metadata request
without an earlier P-side read.

The compiler and verification tool remain unchanged. The historical
xmeta loads used verification-tool commit
7af777daa2130dff6b77289e410a0e3e1cdbb473; per-request identities for the
other retained loads are in the eligibility record. Production and test
lines changed: zero. Raw checkpoint evidence:
/workspaces/kprog-raw/xmeta/xmeta3-early-read.json.

Next: select another compiler problem with an acceptance opportunity
from the coordinator census. Reopen destination tracking when a request
without an earlier frozen P-side read is identified. The additional
claimed xargtype destination pair still has no request IDs in its receipt.
