# Tetragon post-JJoagQ stack-release expansion diagnostic

One permitted logging diagnostic captured the exact retained B generated at
5bf92eb91045bc314b24c0c92aa35f66d239cc0a. Verification source was
c65d03ba6587a59916d4e33853e8757c12664b10. The Spark KVM guest had 16 GiB
(MemTotal 16,342,532 kB). Archive member modes and artifact identities were
preserved. The guest image, native-link, verify-b, input archive and result
checksums are recorded in analysis-summary.json and artifact-identity.json.

The retained indexed verdict remains refused at 16,777,217 processed instructions
(limit 16,777,216), stack 504 bytes; max_states_per_insn 23, total_states 840753,
peak_states 873565. The diagnostic ends at B245470, the same instruction as the
ordinary load. Read-only index observations before and after are equal. This
session made zero ordinary loads, generations, comparisons, claims or verdict
additions. The diagnostic accompanies the retained verdict.

The rotating buffer contains 796,510 instruction visits across 4,400 B indices.
P0x1900 accounts for 698,069 visits. P0x18d0–P0x1940 accounts for 698,606.
The eight hottest 256-instruction ranges together have 587,475 visits; all map
to the helper expansion at P0x1900. B246016–B246271, B246528–B246783 and
B247040–B247295 each have 74,025 visits. These are buffer observations, not a
complete chronological trace. 1,098 visits lack a matching reconstructed source
mapping and are excluded from the P histogram.

B245365, B245367 and the actual helper call at B245368 each have 369 visits.
B245369 has 316 visits and samples R9=-208. It compares R9 with -287;
B245375 writes an unspecified scalar byte into the simulated stack;
B245376 tests R9 against -287. Source lookup follows
ARM64_SIM_BPF_CALL_bpf_map_lookup_elem (arm64_sim_local_bpf.h:2533),
ARM64_SIM_L_HELPER_POINTER_RESULT (:2508), ARM64_SIM_L_HELPER_CLOBBERS (:2393),
and ARM64_SIM_L_STACK_RELEASE (:808). The last macro uses fully unrolled byte
and tag loops over ARM64_SIM_STACK_BYTES=288 with ARM64_SIM_STACK_BIAS=288.
This stack cleanup is a measured contributor inside the dominant helper
expansion. No independent fault in the map lookup itself is established.

The reconstructed generated source matched 1,587 of 1,589 BTF source lines,
including line 17984 at P0x1900. The two unmatched lines are listed in
mapping-evidence.json. Native proof and generated B identities are retained;
instruction-evidence.json records B instructions, states, source mappings and
the macro chain. The full compressed state capture, histogram and 44,279,475-byte
result archive remain under /workspaces/kprog-raw/atetframe94/.

Candidates 7cf357def8, 368bac493d and 5bf92eb910 were restored in the task
worktree as 456a264250 and 3fbca09a9b. All 14 focused tests passed with both
kprog and kprog/arm64 on the import path. The earlier import-path failure is
kept in focused-tests.log. No new lowering change or production landing was
made. The worktree was saved and removed at
/workspaces/kprog-raw/worktrees-saved/kprog-atetframe94-20261206T035435Z.

Named acceptance counts: Tetragon 0/1 before and 0/1 after. BCC, Cilium, Katran,
OTel and Tracee each had zero named requests processed. Their application-wide
counts were not refreshed. The other fourteen requests keep their verdicts.
The diagnostic and analysis completed, and transfer server 443913 was stopped.
Spark worker 1832124 and guest 1832145 finished the archived diagnostic; there
is no pending measurement or local job.

Exact next step: restore the saved candidate prerequisites in the next task
worktree and reduce the measured helper stack-release expansion, using source
stack-frame facts or an equivalent bounded representation. Preserve released
byte values, tag resets, helper clobbers, live stack cells and source SP; add no
runtime checks. Generate only post-JJoagQ, compare with the retained B using
bsame.py, claim and load each different B once in a 16 GiB guest, then record its
verdict. Land on the named gain with freeze evidence, and handle the other
fourteen afterward. The processing limit remains the blocker to landing.
