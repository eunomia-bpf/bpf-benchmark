Captured source interval review, copyhelper180

The retained candidate a22d2e58b0 preserves the four-byte source tail endpoint. Candidate b133a4dbd3 additionally carries the captured source-base and remaining-length relation through the recognized seven-instruction bulk-copy loop. Every reaching entry proves source=base+remaining, counter=0 and 8<=length<=bound-remaining. The existing induction proves counter values 0,8,...,(length&~7)-8 at reads. Consequently remaining+counter is within [0,bound-8]; its remainder modulo bound-7 is identical. Scalar interval materialization precedes typed base addition. Native load/store order, destination arithmetic, register updates and loop transitions remain as decoded.

The source-address emitter retains the ordinary source-domain lowering outside map values and the independent destination-domain lowering. The matching proof excludes external entries into the recognized loop body, locked instructions and altered induction. The unrelated uncommitted append_x86_strided_copy edit was removed because it used an undefined address variable.

Focused checks passed: 1046528 bulk-read offsets; 49152 modular tail-byte cases, including base wraparound; eleven tail-proof mutations; five bulk-proof mutations; Python syntax compilation. These checks are about address equivalence and conservative proof matching. Stock checker verdicts are recorded separately for the generated objects.

Design sentence: A once-verified, faithful (no-sanitization) ISA interpreter, specialized to P. After verification the only change to the code is LTO, which preserves its semantics.
