# arm64 Tracee jump-history state capture

Named requests post-djjiwy and post-zxoS6w retain their indexed verdicts at b78677d4ca6000b6e5e56cb26f1b979e02511e79. Tracee named counts: accepted 0/2 -> 0/2; refused 2/2 -> 2/2. Application totals belong to the coordinator census. This task generated zero new objects, added zero verdict loads and ran one logging-only capture of post-zxoS6w.

The task restored the byte-width candidate on the recorded current-master base. git diff --check passed. A 16 GiB Spark1 KVM guest used the retained object, map context, kernel image and verify-b from ajump10-v4. The capture changed syscall logging arguments only, using agenerr21's rotating level 6 capture with a 1,073,741,823-byte buffer. identity.json retains the kernel and loader identities. The Spark-side object hash equals the baseline record. This diagnostic remains separate from the indexed refusal.

The captured buffer contains 870,488 instruction records across 221 instruction indices. Its two most frequent observed branch-state entries are 3869 -> 3871 and 3872 -> 3859, 10,062 occurrences each. The 3657 -> 3658 entry occurs 5,031 times. These are occurrence counts in the rotating buffer. The diagnostic retains the refusal at B3657: 65,537 jumps, 4,944,300 processed instructions, stack 440+24.

The three entries map to generated line 10842, ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(4095), at native call P 0xd5c. The preceding instruction is P 0xd58 (mov w1, wzr). All five selected BTF source lines match the reconstructed byte-variant source exactly. P mapping uses the native label rather than assigning the preceding comment to the call.

After normalizing allocation and reference identifiers, fp-16 has 2,516 distinct intervals at the three measured entries. At B3657 the fill-length R9 is either 1 or [1,4095]. fp-376 and fp-432 each have two interval forms; the inner numeric iterator has depths 1 and 2. The fp-16 write at B3700 maps to P 0xb1c, sub w24, w24, w2. B3796 maps to the P 0xd70 comparison of w24 against 0x4000 and its branch at P 0xd74. The filled-byte loop is repeatedly entered with this varying outer scalar state. branch-values.json retains normalized values and frequencies. This identifies a state-growth site; the rotating buffer does not establish a sole cause for all earlier history.

No production change landed. The restored patch remains in the saved worktree directory named in result.md. This session completes the prompt's measured-cause endpoint. No generation, guest, capture or collection process remains running.
