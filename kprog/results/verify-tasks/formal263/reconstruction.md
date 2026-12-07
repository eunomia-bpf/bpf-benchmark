# Guarded byte reconstruction

The matcher uses two consecutive native byte guards before SHL. Let m = 2^k - 1 be the complete low-bit mask, h the high-byte comparison constant, and c the byte shift count. The original high guard fixes b & (255 ^ m) = h, with h & m = 0. The low guard compares b & (m ^ 1) against an even threshold. Its predicate is identical when bit zero is retained: b & m has the same comparison result.

On the original high-guard fallthrough, b = h | (b & m), so native SHL produces ((h << c) & 255) | ((b & m) << c). The matcher requires m << c <= 255. It retains the high comparison, both original branch targets, flags and the architectural partial-register write. It substitutes this identity for reconstruction from a separately copied full scalar. Alternate entries into the sequence and mismatched registers, masks or constants use the existing general reconstruction.

For post-l8qdMM, h=64, m=15 and c=2. The high contribution is zero. The original low predicate retains values 6..15, yielding {24,28,...,60} after the byte shift. No new condition is added. Overlapping-store invalidation and the REP entry-relative writeback candidate are retained.

The production matcher is exercised on 640 combinations and 163840 byte cases, including full-byte predicate and shift equivalence, plus six fallback cases. formal262 interval_host.c separately executes native instructions for 512 byte/base cases; this task retains its output in interval.json. The named generated C excerpt is recorded with its source hash. The changed B received one indexed acceptance; earlier verdicts keep their original B and source.
