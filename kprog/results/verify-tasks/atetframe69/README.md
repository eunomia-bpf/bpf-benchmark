# Tetragon post-JJoagQ sign-branch evidence

B at 5d8324c98e049a00ae456673f9b3b2c090f46cec retains its indexed refusal: B33804, 702,715 processed instructions, frame 504 bytes. Verification source was c65d03ba6587a59916d4e33853e8757c12664b10. Read-only index lookup returns one matching load. This session performed zero generations, claims and loads. The predecessor bsame comparison remains `different`; no new B was produced.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | retained frame group | 0/16 | 0/16 |

Other applications had zero generation and zero loads. Group counts retain atetframe67's scope; this is not a new application census.

The saved candidate was restored as aa107a7731 for inspection. B33802 adds 8, B33803 copies the result, B33804 complements it, B33805 shifts it right by 63, and B33806 branches on that value. This sequence computes `PL = !N` for P0x2fe0's `b.pl` after P0x2fdc's `adds x2,x8,#8`. Changing overflow V alone leaves this sequence in place. P0x2fe4 also tests x2 bit 63 with `tbz`; its generated instruction B33808 is a signed comparison. B33808 is present in retained B but has no separate checker verdict: the recorded load stopped at B33804.

The register representation is a union of pointer, 64-bit and 32-bit views, with one tag. These views are not independent numeric and pointer values. Map-value helper results write the pointer and MAP_VALUE tag. Materialization supplies numeric bases for STACK and RETURN; the map-value path keeps the pointer bits. Copying that value retains its pointer type. The existing scalar offset cannot represent the full addition result's high bit.

The analysis checks `((result ^ UINT64_MAX) >> 63) == !N` on 20 arithmetic cases; six distinguish full-address PL from offset-only PL. These are arithmetic examples, not measured native map addresses. Base 0xffff000000000000 plus offset 144 plus immediate 8 gives N=1, PL=0; offset-only 152 gives N=0, PL=1. Substituting offset flags changes this predicate. This evidence identifies a lowering limitation and does not classify P as semantically refused.

The task ends at its measured-cause condition. No new production modification was made. No frozen path was opened for an edit. Candidate aa107a7731 was saved by wt.sh drop to /workspaces/kprog-raw/worktrees-saved/kprog-atetframe69-20261206T012719Z and the worktree was removed. The candidate remains unlanded because the named request has no acceptance gain.

Next: at the defining map-value result, establish a scalar full-address representation equal to P's numeric address; propagate it through the addition and spill/reload path; use it for both P0x2fe0 PL and P0x2fe4 TBZ while preserving the typed pointer for memory accesses. Establish that equality before attempting an offset replacement. Then generate post-JJoagQ, compare against retained B with bsame.py, claim and load a changed B once, and land on a named-request gain before the fourteen remaining requests.

Raw analysis: /workspaces/kprog-raw/atetframe69/. No background jobs were started. The prior source, B and verdict remain recorded.
