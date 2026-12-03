# arm64 range refusals

Baseline: verify-census-arm64/20261203T155038Z (812fb9e4fc).
The 31 named requests have 0 accepted before this step. The retained results
after this step have 2 accepted: post-7wxpvs and post-tPFH2B.

| Application, named requests | Before | After |
|---|---:|---:|
| Cilium | 0/1 | 1/1 |
| Tetragon | 0/13 | 0/13 |
| Tracee | 0/17 | 1/17 |
| Total | 0/31 | 2/31 |

BCC, Katran and OTel have no requests in this group. Application-wide and
all-program counts remain the coordinator census's responsibility.

Twenty-one requests were generated. Twenty changed B objects received their
first per-request load in a Spark1 KVM guest; post-nlZ2UW's unchanged B kept its
retained refusal. The four-request candidate comparison kept post-7wxpvs's
accepted verdict because bsame reported the same B. The other three changed
candidate B objects each received one load and remained refused. These are
23 first loads in total. The ten other named requests remain with aptr5's
aptradd cohort and retained their recorded refusals.

The existing shaping accepts post-7wxpvs (131251 processed, stack 392) and
post-tPFH2B (19691 processed, stack 344). Generation identities and hashes are
in manifest.json; the initial worktree source was 958b9cca080f96e43ed7847e0b514c3155013c21.
Each generation's actual start/end revisions are retained individually.
The loads used kprog/verify revision 2bd897813666ac8b475ef08c9d874681cc8c03e8.
The archived verify_guest.py SHA-256 is pinned in every batch manifest.
Spark host spark-9773 reported Image MD5 065adde5e59bd2c7e5849a33265ac514.
All completed guests reported ACENSUS2_GUEST_STATUS:0 and powered down.

The two-line pass-2 candidate is commit 43b30e190e:
Preserve the original scalar at arm64 slice comparisons.
Production delta: +2/-0 lines in kprog/verifier_range_shaping.h.
It preserves the scalar cell's bits and tag with an identity barrier.
The candidate has no accepted gains and was not landed.
Its patch is saved at
/workspaces/kprog-raw/worktrees-saved/kprog-arange-20261203T190714Z/0001-Preserve-the-original-scalar-at-arm64-slice-comparis.patch.
The worktree reaper saved and removed the tree at 19:07:14Z, age 181 minutes.
No generation or load remains running. P, the checker and timing inputs were unchanged.

programs.tsv names every request's before/after verdict and owner, and gives
P instructions for newly diagnosed refusals. baseline-instructions.txt.gz and
instruction-neighborhoods.txt.gz retain checker states near the refusing B.
source-windows.txt.gz retains the corresponding generated-C windows.

post-leyAZW is P-side: P 0x3990 forms proc_info_map + 280; P 0x39a4 bounds the
string loop by 4095; P 0x39b0 reads a byte at that address plus x9. The stock
checker reaches x9=88 and offset 368 in a 368-byte map value. P stays frozen.

The 13 Tetragon requests now refuse at B5192, addition of 0xffffff80 to a map
pointer (6862 processed, stack 376). P 0x9f8 subtracts 127 in W arithmetic;
0xa04 selects that W result for an unsigned count >=127; 0xaf8 adds its
zero-extended X value to the pointer. The checker shows the count 0xffffffff.
This names native arithmetic present in P; provenance and reachability of
that count remain to be established before a P-side conclusion.

The remaining maximum-range cases are post-nlZ2UW (candidate B26599,
1415854 processed) and post-rBe7PB (candidate B18916, 25883 processed).
Their native stores are 0x2ac0 and 0x1204 respectively. The checker constrains
one masked halfword to <=31999, then independently masks the original value
to 65535 for the address. The candidate identity barrier does not retain
that relationship. post-tEHD9B and post-LZV15h reach the 16777217 processed
instruction limit. post-j1Jnx6 still has an arena range refusal at B64140;
its P read is 0x2424, ldrb w11,[x9,x10].

Next: start from programs.tsv and source-windows.txt.gz. In a fresh task
worktree, extend Arm64Ranges.append_access_range's existing halfword guard
representation to keep the compared masked halfword as the address operand
across the joins preceding P 0x2ac0 and 0x1204. Start with retained candidate
objects and logs under /workspaces/kprog-raw/arange/candidate and
candidate-verdicts; generate only after a new change and compare with those
objects before any load. Do not reload the accepted post-7wxpvs and
post-tPFH2B objects. Trace the Tetragon count definition before classifying
its arithmetic. Route the two complexity refusals and post-j1Jnx6 with
their retained evidence. The ten aptr5 requests remain under that task's owner.

## arange2 continuation, 2026-12-03

Session entry was 2/31 accepted; session exit is 2/31 accepted.
Cilium remains 1/1, Tetragon remains 0/13, and Tracee remains 1/17.
BCC, Katran and OTel have no named requests in this group.
Application-wide counts remain with the coordinator census.

Candidate `300a651425e0073f084cc74b7520df18fbb10698` changes pass 2 by +23/-9 lines in
`kprog/verifier_shaping.py`. It carries the masked halfword tested by
UBFX/CMP through a uniquely entered taken B.LS edge to its UXTH address,
including the joins before post-nlZ2UW P 0x2ac0 and post-rBe7PB P 0x1204.
The equivalent branch, CMP operands and address calculations matched for
262144 native W inputs. The matcher retained generic lowering at an
alternate branch entry, a fallthrough entry and an indirect entry.

Four newly generated B objects differed from their latest retained objects
and each received one first load in a Spark1 KVM guest. post-7wxpvs remained
accepted (133499 processed, stack 312); post-tPFH2B remained accepted
(20109 processed, stack 256). post-nlZ2UW now reaches B25955 with
16777217 processed (stack 416); post-rBe7PB now reaches B14778 with
16777217 processed (stack 352). Both are processed-instruction-limit
refusals. A second source representation computing CMP flags from the same
halfword generated two executable-identical B objects; bsame retained their
verdicts with zero additional loads. The two accepted programs' generated
source was identical between these representations.

The candidate gained no accepted request and was saved with `wt.sh drop`.
Its saved path and hashes are in arange2-manifest.json. The verification
tool revision was 2bd897813666ac8b475ef08c9d874681cc8c03e8. Both guests
reported ACENSUS2_GUEST_STATUS:0 and powered down; their kernel Image MD5
was 065adde5e59bd2c7e5849a33265ac514 on spark-9773. No job remains running.
The source patches are retained beside the per-generation identities because
the generation records' source_diff field did not include the shared shaping file.

All 13 Tetragon requests have the same native count instruction windows.
P 0x3e0 stores 4096 to process_call_heap + 0x550; P 0x4ec reloads the
mutable map field. Its recorded map shape is type 6, flags 0. The stock
checker treats the reload as an unconstrained u32 and reaches value 9 at
B1524. P 0x4f0 subtracts 10 in W arithmetic, producing 0xffffffff.
P 0x4fc takes the signed error path for 9; P 0x50c still branches to
0x9f8. The unsigned select at P 0xa04 retains 0xffffff80, and P 0xaf8
adds that zero-extended count to the buffer_heap_map pointer. B5192 refuses
this addition after 6862 processed instructions. This is P-side native
arithmetic for a map reload value admitted by the standard memory model;
no bound on that reload is established by P's error path. Each request's
native object hash and instruction evidence are retained in the manifest.
P and the stock checker remain unchanged. The earlier post-leyAZW P-side
receipt and the ten aptr5-owned requests keep their retained results.

Next: create a separate complexity task for post-nlZ2UW and post-rBe7PB,
starting from raw arange/iteration2/gen, iteration2/verdicts, the saved
candidate, and arange2-evidence.txt.gz. Inspect the repeated string-copy
paths preceding the instruction-limit locations and their register/tag
updates. These B objects already have a first verdict; compare any new B
with bsame before a load. Tetragon's native count evidence is complete;
its frozen P keeps the recorded refusal.
