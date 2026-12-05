# Tetragon counted-fill loop state reduction

Named application: x86 Tetragon, 14 requests sharing post-13aOPX B.
Before: 0 accepted / 14 refused. Current retained verdicts: 0 accepted / 14 refused.
The B at ee0dd7b5d62ca61b5a216728ebbd64ce9a15723e is refused at B64357/P0x22f0 after 16,777,217 processed instructions; frame 496 bytes, rounded chain 512 bytes.

The completed xtetlimit8 capture contains 554,565 instruction visits over 1,180 distinct instructions. B60069-B60070 and B60073-B60079 each have 7,358 visits at P0x2224 (the counted fill). B60076 destination offsets vary from 64 through 79; B60078 byte indices vary from 0 through 15 and simulated stack offsets from -216 through -201. B61505-B61506 at P0x226d have 2,833 visits, with Boolean OR operands 0 or 1 and the carried scalar interval 1..0xffffffff. measured-cause.json records the instruction mappings and sampled differences. The full capture is compressed at /workspaces/kprog-raw/xtetlimit8/diagnostic/full-state.log.gz.

Candidate a2f09aaed080ad9b5998ba8119f433ca50dc1da1 restores the range-tag candidate as 7bd76556fd and adds eight-way partial unrolling to the counted copy/fill loop. It preserves increasing byte order, all native unsigned counts and per-byte memory operations. This follows design.md: specialize a faithful target-ISA interpreter and give B to the stock checker. Production delta from the task base: +53/-13 lines; freeze evidence: +3 rows. The new step adds one production line and one freeze row.

Checks: 287,776 range-erasure cases passed; 6,336 old/new fill/tag cases matched; 1,025 ordered unsigned-count cases passed using clang-18 -O2 -Werror. Source and verification-tool hashes are in source.json.

Generation completed with exit 0. bsame.py reports different B from xtetlimit7. The generated frame is 496 bytes; rounded section sum 512 bytes, with .text frame zero. The shared verdict index granted the first-load claim. The guest load is running.

The generation and conditional load pipeline started at 2026-12-05T17:56:26Z, PID 61435. Expected finish approximately 18:00Z based on the prior generation/load duration. Generation alone has the 6 GiB address-space limit. The guest load is outside that limit. The driver compares with xtetlimit7 using bsame.py, stops on identical B or any retained claim result, and records one newly claimed B verdict with vindex.py add. Raw output: /workspaces/kprog-raw/xtetlimit9/.

Next: inspect pipeline.exit, gen.exit, comparison.txt, frames.json, claim.json and verdict.json. If the named requests gain and the call-chain frame meets 512 bytes, land xtetlimit9 with wt.sh land and append the final verdict. Otherwise retain the measured evidence and save the candidate with wt.sh drop. The worktree /var/tmp/kprog-worktrees/kprog-xtetlimit9 expires within three hours of creation.
