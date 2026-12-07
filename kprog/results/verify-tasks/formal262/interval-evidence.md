# Guarded copy-length interval for post-l8qdMM

Request: x86_kvm_corpus_20261201_143829_608812-post-l8qdMM.
Restored candidate: 7793f0223f, carrying ca5d2ea841, 54db6badc5, 1c649b5236 and e4e35099de.
Endpoint: the native interval is established and recorded with file and line. The saved candidate remains unlanded.
Design: kprog/docs/design.md:106-108 describes a faithful ISA interpreter specialized to the target program and ordinary abstract-interpretation analysis.

## Producer and guards

All references below have numbered excerpts in interval-excerpts.txt and file hashes in sources.json.
The generated C is /var/tmp/kprog-tmp/formal260/gen/x86_kvm_corpus_20261201_143829_608812-post-l8qdMM/generated/trusted_x86.bpf.c.
At C:1212-1216, generated P0x6d0 zero-extends the byte at RSP+56 into ECX. Let this byte be b, with 0 <= b <= 255.
C:1217-1228 copies ECX into EDX, masks DL with 240, compares DL with 64, and exits on inequality (P0x6d5/P0x6d7/P0x6da/P0x6dd).
Thus the fallthrough satisfies b = 64 + n, with 0 <= n <= 15. ECX still contains b.
C:1230-1244 copies ECX into EDX and tests (b & 14) >= 6, at generated P0x6e3..P0x6eb.
Because the threshold is even, (b & 14) >= 6 iff (b & 15) >= 6. Combining the two original guards gives exactly b in {70,71,...,79}, or 0x46..0x4f.
The original request disassembly has the same mnemonic sequence at native offsets 0x6de..0x6ff (native.dis:754-763); generated C labels are recorded separately, rather than treating the offsets as identical.

## Partial-register result and copy length

At generated P0x6f1 (C:1245-1247), native SHL CL,2 computes (4*b) mod 256 = 4*n.
Consequently the exact set is {24,28,32,36,40,44,48,52,56,60}; its interval hull is [24,60].
The earlier MOVZX established zero upper ECX bits; the following MOVZX ECX,CL (C:1249-1251) therefore returns exactly this byte result.
C:1252-1257 adds R14D and subtracts 20 modulo 2^32. The length is (4*n + R14D - 20) modulo 2^32.
The recorded refusal path has R14D = 20 (formal261/provenance.md and its retained log), so its length is exactly the above set, with no wraparound.
The two immediate base definitions in generated C are R14D=40 at C:992 and R14D=20 at C:1026. The CPU experiment covers both values without asserting reachability of every combination. Base 40 produces {44,48,...,80}.

## Where the static relation separates

kprog/verifier_shaping.py:1457-1465 reconstructs the original even-threshold byte predicate using the low-bit mask 15.
kprog/verifier_shaping.py:1470-1479 reconstructs the shifted byte as ((raw << 2) & 195) | ((low & 15) << 2).
This reconstruction equals native SHL CL,2 for every byte, including bytes that take either original exit.
For bytes admitted by the high-nibble guard, the first term is zero: (b & 48) == 0. The necessary upper bound therefore comes from the earlier native guard, rather than from a new bound on the copy.
In final261.ll:7325-7341, the high-nibble comparison consumes %3848, an identity-assembly copy of %3847. The low-nibble branch consumes a further identity-assembly copy %3860 at final261.ll:7356-7359.
At final261.ll:7362-7364 the reconstruction separately uses raw %3847 & 48, ORs it with %3861, then shifts by two. These values are equal to their native inputs at execution, but the recorded abstract state does not carry the earlier masked-comparison preimage back to the raw scalar.
Candidate B3053-B3057 copies W1 into W2, masks W2 by 240 and tests equality with 64 (candidate.dis:3498-3502).
B3062/B3065 tests the low-nibble copy against 6. B3066 masks raw W1 by 48; B3067 ORs it with that low value; B3068 shifts by two (candidate.dis:3507-3513).
The retained log reports the corresponding widened interval [24,252]. The native guarded set established above is [24,60] with stride four.

## Stack-cell consequence on this path

The copy begins at arena index 56. Generated P0x7a4..P0x7bd advances its qword-loop index by eight, with the comparison testing the next sixteen-byte span; P0x7bf/P0x7c2 chooses the four-byte tail (C:1370-1402).
P0x7c7 stores the tail at RSP+RDX+56 (C:1410-1411). final261.ll:9351-9354 derives that destination and its four-byte end from the same index.
For base 20 the copy writes [56,56+length), with maximum end 116. For base 40 its maximum end is 136. Both are disjoint from saved map cell 24 at [192,200).
The interval evidence excludes the recorded abstract tail reaching cell 24 on the base-20 guarded path. It does not establish acceptance or a safety verdict for the entire program.
Overlapping stores still require metadata invalidation. The saved candidate retains that invalidation.

## Executed evidence and retained verdict

interval_host.c runs the actual native guard, partial-byte shift, MOVZX and arithmetic instructions for all 256 input bytes and both bases. It compares against the source predicate and generated reconstruction, then enumerates the qword/tail progression.
interval.json records PASS: 512 native cases, 20 guard fallthroughs, 492 exits, 256 reconstruction cases, 125 qword stores and 10 tail stores; maximum copy ends 116/136.
Compilation used -Wall -Wextra -Werror -O2 -fsanitize=undefined -fno-sanitize-recover=all; execution used taskset -c 16-19. commands.txt records the recipes.
The restored REP checks pass: MOVS 665600 (332800 overlap/alias), STOS 650, handler 67, specialization 566. focused.log.gz keeps the full log.
bsame.txt reports the retained formal260 B is the same canonical B as formal259, digest 6a4efde043a8f8300a1fc0f8fee7dce9686b96f78b9256de52301e1f3735504b.
lookup-summary.json keeps the indexed formal259 refusal: one matching load, B3891, 5849 processed instructions, 272-byte frame. New generations: 0. New loads: 0. Each retained acceptance keeps its recorded source and B.

## Exact next step

Preserve the preimage interval of the original high-nibble equality guard on the same byte scalar consumed by the low-bit guard and shift. Prove the rewritten predicate and partial-register result for the full byte domain, keep flags and overlap invalidation faithful, then run the focused REP checks.
Generate only post-l8qdMM from that changed task source, compare against the retained B using bsame.py, claim its actual context and load a different B once. Keep the other four requests' retained acceptances. Land only on the five-request acceptance condition, then launch the requested background make check.
