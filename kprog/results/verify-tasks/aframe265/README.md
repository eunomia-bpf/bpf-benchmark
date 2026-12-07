# aframe265: typed region sequence integration

The generator candidate integrates the measured native-region storage recipe after memory typing and selects LLVM Basic allocation with direct BTF object emission for extracted regions. This follows design.md pipeline step 2, compiling the faithful specialized interpreter before ordinary static checking. The saved commits and exact continuation are in result.md; no production change landed.

Fresh post-5VMIVk generation at bfcce1a095 completed native linking and preprocessing, then ended after 100.9 seconds with Clang frontend allocation failure (frontend exit 134; driver exit 1) under 6291456 KiB. The allocation site is Value::setMetadata called by EmitStoreOfScalar. No target object or checker verdict was produced. The integrated pipeline has no new frame result; the 512-byte rounded chain belongs to aframe263's retained diagnostic.

The 82 fixtures each cover 65536 inputs at O0/O2. The additional absent-boundary check preserves canonical LLVM IR and helper layout. The implementation header participates in the existing source manifest. counts.tsv keeps the inherited census counts; programs.tsv records this generation error separately from the 19 ungenerated requests. No comparisons, claims or guest loads occurred. All jobs ended and the worktree was saved and removed.

Raw evidence: /workspaces/kprog-raw/aframe265/. evidence.tar.gz retains compiler logs, exact commands, test outputs and index scan. frontend-failure.json identifies the failed compiler stage. Production candidates remain unlanded.
