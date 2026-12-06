Copy/fill guarded copy interval candidate, round 96

Recovered the production chain through 29c24ce75f in the authorized task worktree. Connected the existing private-stack guard and stride-eight copy analysis to the x86 entry emitter. The recovered analysis identifies loops at P 0x43a9, 0x458b and 0x4752 with a 4095 mask, preserving the native bound rather than adding a runtime condition. Production changes follow design.md's faithful interpreter without inserted checks and ordinary stock-verifier analysis.

Instruction evidence: B576408 is the 64-bit store at P 0x4758. P 0x46f0/0x4716 compares the unmodified private count against 4094 and branches away above it. P 0x472f masks the destination offset by 16383. The retained LLVM type metadata places msg_generic_kprobe.args at byte 144 with length 24000 in a 25632-byte map value. The maximum source copy end is 144 + 16383 + 4094 = 20621, within that map. This operation has a lowering interval cause. The earlier B at 29c24ce75f remains refused at B576408 after 1,651,603 processed instructions, with stack depth 512; its recorded verdict stays with it.

Validation completed: five recognition cases and 4087 native/iterator length cases pass. Recovered storage, scalar-region, helper-output lifetime and unused-cell checks all exit 0. New B frame measurement and checker verdicts are pending, so the candidate is not landed.

Candidate commits (production):
92c892c641491f401a9cb58589cb7c04b84e4212 Preserve guarded qword copy intervals in x86 emission
8332ba9cdda5d0f0fe319e0b101c543a2e71df47 Remove unreferenced private cells after scalar reconstruction
a84ad89ca151dbbde1ab3daa6c03997958b16f9d End full-width helper output lifetimes at their definitions
58a93e8e58a0d569d41662eec89ed1c8ab77ee27 Recover width-preserving frame storage candidate

Retained counts before -> after (round95 basis; no new census): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2.

Background pipeline PID 200100 (generation child 200101 at 2026-12-06T00:57:58.525090+00:00). The pipeline started near 00:57 UTC, with generation expected around 01:06 UTC and loads around 01:10 UTC. Generation has its own 6 GB limit; guest loads run outside it. Logs and evidence are under /workspaces/kprog-raw/copyhelper96/. Generation writes generation.exit and gen/<request>/gen.json. The pipeline then compares each generated B against copyhelper94/final-gen with bsame.py, claims changed B, loads only reserved B once in fresh loads/loads-<request>/, adds indexed verdicts, and writes load-0.exit and load-1.exit. Retained and busy claims stop before loading. The two requests are processed sequentially so equal B can reuse one indexed verdict.

Exact next step: after the pipeline outputs exist, read generation.exit, load-0.exit, load-1.exit, gen provenance, loads/*.frames.json, loads/*.bsame.txt and loads/load-decisions-*.json. Summarize each actual checker log with coordinator/tools/vlog.py, and attach its first refusal instruction and processed count. Land with wt.sh land copyhelper96 if the named requests gain. Otherwise inspect the new first refusal, preserve its verdict, then save/drop with wt.sh drop copyhelper96 and commit the completed receipt. Do not regenerate or reload retained B. Preserve all raw records; remove completed compiler intermediates only after their step ends.

The live worktree is /var/tmp/kprog-worktrees/kprog-copyhelper96, created 2026-12-06T00:51:03.796217+00:00, TTL deadline 2026-12-06T03:51:03.796217+00:00. Keep it until the running generation/load pipeline ends. No production changes have landed. Pending blocker: new B generation and first verdicts. Only the background pipeline remains, so this session ends under the no-wait rule.
