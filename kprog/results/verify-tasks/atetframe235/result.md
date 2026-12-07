post-BZEDvA: reduce fixed-release coordinate spill lifetimes.

Previous pipeline atetframe234 completed with candidate 21e1f66613: frame 592 B, 184424 instructions; no claim or load. Its ordered MIR has 19 default objects and 52 spill slots. Retained e15887d196 has the same 19 default objects and 41 spill slots, frame 504 B. The net addition is eleven 8-byte spill objects (88 B); the candidate tail slots are IDs 60 through 70. measured-cause.json retains each tail object and its first five instruction uses from the saved 21e1f66613 ordered MIR. Object numbering is local to each generated function; the eleven additional objects are a net count, not a claim of one-to-one correspondence. The retained B remains refused at 16,777,217 processed instructions, first refusal B231568/P0x598. The prior complete capture attributes 3,205,254 visits to P0x1978.

Candidate bc1b0f506165fafa23fb66bf82b78aac129ae8fc restores the predecessor interpreter route and uses one clipped 32-bit cursor for the fixed release. Its identity register dependency carries that cursor between independent byte inputs, ending the signed coordinate live range before the byte loop. Byte values, ascending independent input reads, wrapping behavior and clipped tag resets retain their semantics. Design basis: kprog/docs/design.md step 2 specializes the faithful ISA interpreter to P, compiles B and submits it to the stock checker. All 61 focused tests pass. The focused suite supplies kprog/arm64 on PYTHONPATH.

State: generation. Candidate frame: pending generation.
Canonical comparison against the last retained B at e15887d196: pending generation.
Indexed claim exits: none (0 retained, 1 reserved, 3 busy).
Completion: null.

Named cohort counts: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals belong to the coordinator census. Each B keeps its own verdict. Source and verification commits are recorded in the generation and comparison artifacts.

Background PIDs: {"driver": "724742", "pipeline": "725531"}. Raw outputs: /workspaces/kprog-raw/atetframe235. Expected generation 2-10 minutes after startup; guest result, when eligible, 5-15 minutes after transfer. The pipeline uses a 16 GiB guest, keeps the 6 GB limit on generation alone, and stops its transfer server on completion.

Exact next step: Read pipeline-state.json, frame-evidence.json, complete.json and the completion receipt. The finite pipeline owns measurement, comparison, indexed load, landing or saving, and its completion receipt. If its outputs are incomplete, continue only the missing step without regenerating B or repeating a claim or load. Captured MIR is under /var/tmp/kprog-tmp/atetframe235/captured-paired; guest outputs, if started, are under /home/yunwei37/kprog-verify/atetframe235 on spark1.
Blocker: generation or guest completion pending.
