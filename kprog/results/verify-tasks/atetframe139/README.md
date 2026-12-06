atetframe139: compact destination tag storage and input provenance lifetimes

The first candidate, 785959d463, stores each destination-local tag word in 32 bits. Each word holds at most eight four-bit tags. Destination groups and sibling nibbles are preserved. Scalar invalidation reads and writes the same compact words. Native proof objects match the retained proof objects byte for byte for both named requests.

Generation completed on the task worktree with ARM64 target BTF, CPUs 8-19, two workers and a generation-only 6 GiB process limit. Both objects differ from their retained B according to bsame.py. Both vindex claims returned 1 (reserved). Each received one ordinary guest load; collect.py validated the uploaded identities and durably added both refusals to vindex. The first-load archive and relay request cover precisely these two reserved B. The verification source commit is recorded per request in comparisons.json; verification code commit is recorded there as well. No retained B was loaded again.

Measured first candidate:
- Tetragon post-BZEDvA: frame 672 -> 640 bytes, 228321 instructions. First direct access beyond 512 is B306 at -600. Its nearest BTF source is the native P load represented by ARM64_OP_LOAD, X23 from X22 + 63, matching the predecessor P0x4c record. Local objects: 19 / 176 bytes; spill objects: 58 / 460 bytes; four bytes of alignment padding. Relative to the predecessor, local storage falls by 32 bytes and spill count is unchanged. frame-evidence.json retains the exact source record and each object. Its first ordinary verdict is refused at B306 after 568 processed instructions.
- Tracee post-TNNfTY: frame 448 -> 380 bytes, 35593 instructions; 19 local objects / 184 bytes and 25 spill objects / 196 bytes. The new B was refused at B34685 after 1582 processed instructions: invalid func unknown#-1. ELF evidence is an unrelocated call with immediate -1, the existing ARM64_SIM_L_UNSUPPORTED_OPCODE path (arm64_sim_local_bpf.h:1881). The instruction and source records are retained; that path was not changed or removed. Its retained accepted B remains accepted.

The next committed candidate, b02813f3c0, omits operand-provenance refinements on pure destinations that are overwritten by the same native instruction. The source analysis found 254 such writes, including 155 MOV, 35 LDP and 20 LDR destinations. Aliased input registers, memory bases/indexes, MOVK and BFI retain their input facts. Native instructions and their output tags are unchanged. This addresses the ordinary-array provenance lifetime contribution measured in atetframe136. Its Tracee B is executable-identical to the first candidate (bsame digest f442f98395b39e30f0952f390ad16cf4aba7bb2766c0fed604bb7b59f17eedac); lookup returned retained/refused, with zero additional loads. Its Tetragon generation remains active. The Tracee frame stays 380 bytes.

Host checks: 28416 updates and 1740672 sibling reads over 15 stack capacities, all 16 tag values; the committed test additionally checks scalar invalidation for every tag at every slot. Existing spill, address reconstruction, map provenance, context tag and input tag checks pass: 41 unittest cases across the six invoked files. The design sentence followed by the production commits is kprog/docs/design.md step 2: simulator 在编译期针对这份数据做特化. All representation changes precede the standard static checker.

Named landed counts, accepted/total: Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0. Full application totals belong to the coordinator census. No production change has landed. Prior verdicts stay attached to their objects and commits.

Generation and load state:
- Generation 2: PID 747051; /workspaces/kprog-raw/atetframe139/generate2.log, generate2.rc and gen2/. Started 2026-12-06 08:27 UTC; expected finish approximately 08:35-08:40 UTC, using the first generation's 421-second measurement as an estimate.
- HTTP server PID 746261, port 20139, log server.log. Its first-load archive was consumed and the result archive uploaded. The server was stopped after result collection.
- Spark relay request /workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/atetframe139-1.sh was consumed; inspect spark-relay/res/atetframe139-1.out and .rc for its worker PID. Its detached worker uses a 16 GiB guest, with no generation memory limit. Spark worker PID 1886920 completed and uploaded its results; the two first verdicts are now indexed.
- Worktree /var/tmp/kprog-worktrees/kprog-atetframe139 is retained for the running generation. It must be landed or saved/dropped within its three-hour TTL.

Exact next step:
1. Both first-candidate B verdicts are indexed refusals in load-results.json; do not reload either B. The exact instruction evidence is in frame-evidence.json and tracee-call-evidence.json. The retained Tracee acceptance remains with its original B. Inspect the generated source and BTF mapping for the new unrelocated call at B34685.
2. Tracee generation 2 and its same-B comparison are complete under round2/; keep its retained refusal without another load. Read generate2.rc and the Tetragon gen2/*/gen.json. Measure gen2 frames using frame-evidence.py with gen2 and captured-inputs paths. Compare each new object against the most recent retained B through bsame.py. Claim only a different B, reuse retained or busy keys, and package a fresh phase/relay request for each reserved new key. prepare-dispatch.py is the completed first-phase reference; its existing claims and server must not be restarted.
3. Land through wt.sh only when post-BZEDvA gains and the named post-TNNfTY B is accepted. Otherwise retain each new refusal with its generating commit and instruction evidence, then save/drop the worktree. If the new frame remains above 512, use the retained local/spill object evidence to reduce the remaining ordinary-array cells. Stop only this task's server when its uploads finish. Commit the completed receipt with csub/commit.sh.

Candidate commits:
b02813f3c07bcdc69216ac6031875b3e6a845a75 Restrict arm64 operand provenance refinements to actual inputs
a056d909dd05e0ff5c698b9482241d582c3f93cd Exercise scalar invalidation at every arm64 tag value
0c62f7fd375d1dab2dd252e6311424a9bef57fc5 Check compact arm64 tag values and sibling preservation
785959d463649b589478146a04e5651d9bd62b54 Compact destination-local arm64 tag words to their used width
e9084a1bfc64a8f90b32d6d99c1621005c9a6782 Reconstruct equivalent arm64 address spills across reaching stores
45404c5e2ebce0ad2724d40696426ee359d46fc6 Carry ordinary array pointer facts through arm64 save and restore
505da16ea707aa51c7ff167f1d2f5900fff5093c Restore compact arm64 provenance lowering on current source
