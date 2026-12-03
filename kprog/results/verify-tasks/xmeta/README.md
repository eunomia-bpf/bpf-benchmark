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
