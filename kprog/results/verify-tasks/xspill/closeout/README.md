# Compiler-option step closed

The primary and supplemental compiler-option measurements are complete. Their per-option records are in ../compiler-options/ and ../measurements.tsv. No measured option brings a pilot within 512 bytes. No production change was made or landed. This session performed zero verifier loads.

| request | architecture | default MIR bytes | minimum measured MIR bytes (option) | selected B maximum direct frame access |
| --- | --- | ---: | --- | --- |
| post-EFJCpH | x86 | 984 | 944 (burr) | 808 |
| post-Gx6qG2 | x86 | 1792 | 1656 (direct-llc) | 1136 |
| post-MtIuQx | x86 | 1032 | 1016 (direct-llc) | 968 |
| post-cFmuAG | x86 | 1048 | 1048 (default) | 1016 |
| post-JnVyYp | x86 | 13608 | 7584 (direct-llc) | not emitted |
| post-TNNfTY | arm64 | 816 | 816 (default) | 816 |
| post-X3O2c5 | arm64 | 776 | 768 (burr) | 768 |
| post-zxouP5 | arm64 | 552 | 552 (default) | 552 |
| post-RMTm3H | arm64 | 576 | 576 (default) | 576 |
| post-bVURI0 | arm64 | 552 | 552 (default) | 552 |

Measurement totals: 80 primary, 30 supplemental and 2 additional allocator records. x86 MIR measurements precede the existing spill packing; arm64 MIR measurements are final frames. The selected-B column measures emitted instructions. The 65536-byte setting on post-JnVyYp is compiler MIR frame accounting for these supplemental measurements; no such setting was passed to a loader or checker.

The default post-JnVyYp packing process, PID 3207263, was stopped after its MIR/bitcode inputs were saved under /workspaces/kprog-raw/xspill/closeout/post-JnVyYp-packing-inputs.tar.gz. packing-stop.json and archive-sha256.txt identify the preserved inputs. Its generation record reports the interrupted command. It emitted no B and has no new stock-checker verdict. The pending probe and selection processes then exited. The pending old load waiter was stopped by exact PID; the final lookup journal reuses all four emitted x86 selections' indexed refusals. No claims or loads were needed.

The nine selected emitted B retain their refusals. vlog.tsv gives verdict, checker message, B index, processed instructions and stack depth; refusal-excerpts.txt gives the register states and nearby branches. final-load-plan.json records current bsame comparisons, contexts and indexed x86 verdict reuse. The five arm64 selection verdicts are retained in ../arm64/ and the raw arm-verdicts.json. Each historical accepted B retains its acceptance.

Named accepted requests at this session's handoff and close: x86 Tetragon 1/3 -> 1/3; x86 Tracee 0/2 -> 0/2; arm64 Tracee 2/5 -> 2/5. The earlier arm64 1/5 -> 2/5 change belongs to aframe32. Application-wide counts come from the coordinator census. This compiler-option step contributes zero acceptances.

Source commit: 5906dd48b07480d61ae8406d205ed9d607b1991f. Verification source commit used by the retained loads: 508fd438b146880fc4b7de0b44b8087745cb7257. Production diff: zero. The source P, checker and timing configuration are unchanged. No timing run occurred.

The next step is source-shape work from ../spill-origins/README.md and the per-request JSON. Keep x86 Tracee mask-result families (312/336 first-store bytes in post-MtIuQx/post-cFmuAG) and Tetragon 0/1 constant families (472 incoming bytes plus 288 literal-1 bytes in post-Gx6qG2; 1672 literal-1 bytes in post-JnVyYp) from spanning broad live ranges. post-JnVyYp also has 1248 OR_rr_32, 1236 AND_rr_32 and 1016 AND_ri_32 first-store bytes. arm64 pointer-offset ADD families contribute 40-176 bytes and initial volatile unspecified-input loads contribute 40 bytes per pilot. Per-slot store histories retain later values and all recorded reaching definitions.

Closed 2026-12-04T02:02:48.083404+00:00. The worktree was dropped after the measurements ended. No background jobs remain for this task.
