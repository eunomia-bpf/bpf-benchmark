aframe129: arm64 copy-tail state capture and constant tag-word lowering

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee). Named cohort before: 0 accepted / 1 refused. After: 0 accepted / 1 refused. Other applications: zero generations and loads. Application totals remain with the coordinator census.

One diagnostic capture of retained B at a44b35e88a completed on Spark1. B SHA256: e1bf04467b506168e2ef8f08ad976ff89f7683dd2a3083bb3e1dacc5654ab67a. The original indexed refusal remains attached to that B: 16,777,217 processed instructions, 448-byte frame, stop B26400. The logging-only capture contains 751,900 instruction records at 14,231 distinct indices in a 1,073,741,823-byte rotating buffer; these counts describe the captured buffer. The diagnostic is separate from the ordinary indexed verdict.

All 3,385 nonzero generated-source BTF records match the restored rendering. B25860–B25871 each have 1,099 captured visits and map to P0x3318, the indexed halfword copy-tail store. B25860 has index-register values 0,4,8,12,16,20,24,28,32,36 in its logged states. B26398–B26400 each have 307 visits; following real instructions through B26418 have 306. They map to P0x2ed4, str x9, [sp, #112]. Full per-instruction counts are in instruction-visits.tsv.gz; instruction-evidence.json retains the exact lines, state differences and mappings.

Leading mapped native ranges:

- /* 0x2e04: bl 0 <bpf_probe_read_user> */: 75039 captured instruction visits, B9602–B10181.
- /* 0x332c: strb w8, [x10, w9, uxtw] */: 63580 captured instruction visits, B22461–B26195.
- /* 0x3318: strh w10, [x11, w9, uxtw] */: 62820 captured instruction visits, B25860–B26046.
- /* 0x3304: str w10, [x11, w9, uxtw] */: 35589 captured instruction visits, B25609–B25797.
- /* 0x3328: ldrb w8, [x2, w9, uxtw] */: 17749 captured instruction visits, B22464–B26103.

These measurements identify repeated indexed copy-tail lowering and fixed-store metadata updates as contributors in the captured suffix. They do not establish a sole cause for the processing limit.

Restored commits d7d4f58bf5 and 7586f2d527 recover the saved chain over master. Candidate 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 updates only the selected packed metadata word when its index is compile-time constant. Dynamic indices keep the existing selection. This follows design.md's once-verified faithful ISA interpreter specialized to the target program. The final metadata bits, native byte effects, registers and flags are preserved. The freeze-open row names the captured instruction evidence. Full metadata-state equivalence passed 131,072 cases over 64 indices, all 256 byte tags, four initial word patterns and both paths. The restored copy-tail native-CFG check passed 3,168 cases.

Source and verification-code commit: 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971. Generation exit: 0. Comparison: different: rel .relkprobe/trusted sec kprobe/trusted. Claim exit: 1. Candidate verdict: pending. Land exit: none. Drop exit: none.

Raw evidence: /workspaces/kprog-raw/aframe129. Spark diagnostic: /home/yunwei37/kprog-verify/aframe129-diagnostic, completed upload (driver 1800127; guest launcher 1800134). Candidate destination: /home/yunwei37/kprog-verify/aframe129-load; relay aframe129-5.sh; transfer port 19729. Workspace PIDs: {"generation": "211199", "pipeline": "211797", "load-server": "214098", "server": "205694"}. Expected pipeline completion around 2026-12-06T01:20Z; this estimate is not a completion record. The 6 GB limit applies only to generation. The worktree deadline is approximately 2026-12-06T04:00Z; the pipeline owns its land/drop action.

Exact next step: Read generation.rc, load-next.rc, postprocess.done and the worktree action logs. The detached after-generation.py pipeline compares the generated B to aframe127 with bsame.py, stops for same/retained/busy, and submits one first load only for a different B with a reserved claim. Its postprocessor indexes the verdict and lands an acceptance or saves and drops a refusal. If a marker is absent after the named process exits, resume that exact stage from its log; retain the existing claim and do not repeat a completed load.

Blocker: the named request has no landed acceptance; the candidate stage and next action are recorded above.
