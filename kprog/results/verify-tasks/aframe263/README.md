# aframe263: compact private scalar alignment

The smallest measured chain decreases from 544 to 512 bytes. The entry/helper frames change from 504/24 to 472/24 bytes by reducing unnecessary alignment on four private one-byte allocations and their ordinary accesses. The compiler follows pointer PHIs/selects and retains the storage contract when an address escapes, is observed or used arithmetically, or reaches atomic/volatile access. The change follows design.md section 编译流水线 step 2, which compiles the faithful specialized interpreter to B before ordinary static checking.

Saved source commits a8258be808 and c4e49dae02 contain the restored candidate and the alignment pass, respectively. The new pass commit has 54 compiler additions, 63 fixture additions / one deletion and two freeze-evidence additions. No candidate is landed. The existing generator entry still needs the complete measured region recipe; no full B or new checker verdict is reported.

All 82 fixtures agree across 65,536 inputs at O0/O2. LLVM verification passes. Both compared IR modules retain 278 debug types, 29 subprograms and two function debug attachments. The IR delta contains 9,472 alignment-only changed lines, including four allocation lines. The live peaks stay 280/96 bytes. Detailed instruction evidence, measured candidates, hashes and test results are alongside this receipt. Counts remain 264/349. result.md names the exact integration and generation step.

Raw logs and exact commands live under /workspaces/kprog-raw/aframe263/. evidence.tar.gz snapshots the measurement logs, stage records, scripts and test output. The direct-use prototype and both additional boundary measurements keep their own records. No background jobs remain.
