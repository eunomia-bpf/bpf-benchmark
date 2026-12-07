Tracee post-xKDiTz: exact numeric stack-coordinate snapshot

Candidate commits: fee7fc0cbb0cde9de8ff580d72d8f13c98fc501b (two-word numeric SP cache); 3345efdbf2f64a5758153b1e1a55f7a0142b5d98 (always-inline word access bodies). Current source and verification commit: 3345efdbf2f64a5758153b1e1a55f7a0142b5d98. The candidate uses current master plus these changes; it does not restore the earlier scalar-spill candidate. The invocation input is sampled once, all 64 bits and native coordinate arithmetic are preserved, and typed pointer representatives retain their representation.

Focused checks: 100000 exact snapshot cases, one sample per invocation even after the environment changes, modular native coordinates, and BPF 32-bit stores and loads. Test script and disassembly are retained here.

Recorded B at 60ba1829a8: refused, processed 16777217, first refusal B19895/P0x2f54, frame 392 B.
Recorded B at 9066338d1e: refused, processed 16777217, first refusal B19702/P0x39b0, frame 424 B. P mapping uses the encoded LDP and following explicit P0x3a54 marker, with the three matching native LDP sites listed in preceding-instruction-evidence.json. Neither retained B was loaded again.
Earlier capture at 8b30b64c18: leading loop B19608/P0x2d44, 769154 visits, 66 incoming states. fp-32 has four live scalar forms and tag 11. Next live scalar fp-248 is stored at B19522/P0x2d34 and reloaded at B19755/P0x2da8; the coordinate cache is the next representation tested. These capture counts stay with their original B.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

State: generation running. Current generation: running. Candidate verdict: pending.
Comparison: pending; claim: pending; log: pending.

First generation at fee7fc0cbb reached the 6 GiB LLVM frontend memory limit in 65.9 seconds; its error and source identity remain under candidate-attempt1. A subsequent invocation retained that error because the request input digest did not change with the shared-header edit. Generation for 3345efdbf2 uses a fresh output directory and scratch. No process limit was increased.

Services: generate.pid=1104596, loadserver.pid=1101342, pipeline.pid=1105090. Raw outputs: /workspaces/kprog-raw/agenerr143. Pipeline deadline: 2026-12-07T04:45:00Z.

NEXT: Read pipeline.done once. The detached pipeline finishes generation, compares against retained B, claims only a changed B, loads it once, collects, and lands or saves the candidate. If generation ends in error, inspect its retained generation.log and continue only the missing step.
Blockers: none recorded
Recorded: 2026-12-07T04:15:41.317930+00:00
