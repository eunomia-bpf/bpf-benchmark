# Arm64 Tracee tag-transfer state measurement

Named cohort: Tracee post-TNNfTY. Before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application-wide totals remain with the coordinator census.

The retained SSA-tag B at d734aa7d264f5d632657c98f16dfed8c548bcbee received one logging-only diagnostic on Spark1. Its indexed refusal remains unchanged. The rotating 1,073,741,823-byte capture contains 581,865 instruction records across 9,486 instruction indices. B11743 through B11748 each appear 6,244 times and map to generated line 66161, P 0x2e04, bpf_probe_read_user. The following tag-transfer loop increments a byte counter while changing tags only at the first byte and aligned eight-byte boundaries. Samples show R1 values 1 through 32 at B11745; R5 numeric values 0 through 31 at B11744, alongside symbolic intervals; and R1, R4 and fp-128 values 1 through 31 at B11749. These observations identify a state-growth site within the capture.

The original and diagnostically loaded B have SHA256 f64a3c2b467fc4ef1cd0c2bd0c7b856d6479c25142776d4ac01c92f1fc161248. The kernel image and verification executable hashes are retained in diagnostic/identity.json. The capture is a rotating buffer rather than a complete chronological trace.

Candidate 52804b7b93 visits the same tag-transfer sites in their original order, advancing directly to the next destination-word boundary. The final increment stops at the remaining length to preserve unsigned arithmetic. Its actual macro matches the earlier macro in 532,480 tag/payload/pointer-state comparisons. Generation completed in 139.7 seconds. bsame.py reports different B. The shared index granted one first load; that load refused at B22644 after 16,777,217 processed instructions. Main/helper frames are 472/32 B; rounded chain 512 B.

Candidate 2117f591ca adds a halfword union view for aligned width-16 architectural-stack reads. The byte assembly remains for unaligned or wider reads. The actual old/new macros match in 259,328 stack-read comparisons. Generation completed in 130.9 seconds. bsame.py reports different B from the striding candidate. Its one indexed first load refused at B22671 after 16,777,217 processed instructions. Main/helper frames remain 472/32 B and the rounded chain remains 512 B.

Raw files: /workspaces/kprog-raw/aframe77/{instruction-evidence.json,histogram.json,source-map.json,diagnostic/full-state.log.gz,aframe77-diagnostic-result.tar.gz,check-transfer.c,check-transfer.log,check-half.c,check-half.log,gen-stride,load-stride,gen-half}. The verification tools are unchanged from worktree base cbd20483f1. No accepted request was generated or loaded.

Both candidate changes remain unlanded. Their commits and the restored seven-commit chain are saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe77-20261205T122634Z. The task worktree was removed. The measured-cause endpoint is complete. Acceptance and the requested 480 B chain remain outstanding.

Note (coordinator 2026-12-05 13:5xZ, sixty-second review): the 480-byte chain target in this receipt came from the coordinator's aframe77 prompt and was a coordinator error; the bound is a call chain within 512 bytes after rounding each frame up to 32 (COMMON.md helper-layout line), which 480 + 32 meets.
