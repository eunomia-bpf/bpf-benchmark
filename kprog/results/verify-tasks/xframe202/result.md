Candidate commits (unlanded):
3fb5162a13 Cover full native tail-diamond snapshot integration
f64d6b83d8 Preserve native copy-tail flags with a bounded bit snapshot
044a10e870 Express masked copy continuation with the native unsigned condition
3828c7aa48 Consume exact numeric copy positions under proved native masks

Implemented the proven native copy-tail low-three-bit snapshot for the five TEST flag results. The full native lane, all memory operations, and native flags are preserved. Eighteen focused tests pass, including the complete tail diamond and rejection when its unchanged lane is unproved.
Generation and first-verdict pipeline is running: PID1813625 (generation PID1813627), started2026-12-07T17:12:09Z. Expected finish approximately17:20-17:30Z, depending on generation and checker duration. Outputs: /workspaces/kprog-raw/xframe202/generation.exit, load.exit, load.json, bsame.log, candidate-layout.json, claim.log, verdict-summary.log, verdicts/. The pipeline uses only post-0s9h2j, one generation process under6GB, and the guest outside that limit. bsame compares against the563cb3f094 B in xframe200; same retains, different proceeds through claim; retained/busy stop; only a reserved changed B with rounded chain<=512 is loaded once and indexed.

Capture563cb3f094 completed once in xframe201; no new capture or verdict load was repeated. Heaviest true cyclic heads:
B31573/P0x1422:254 visits; differing R5,R7,fp-288,fp-296,fp-304,fp-312,fp-320,fp-376,fp-392,fp-424. R5 has128 recorded forms, including upper scalar intervals while its tested bit is0/1.
B31764:254 visits; no direct source line, between P0x1476 and P0x1490; differing R1,R3,R4,R5,R6,R7,fp-280,fp-288,fp-296,fp-304,fp-312,fp-320,fp-392,fp-424.
B75122:86 visits; inline byte-load return with no unique P; no differing values in captured head records. Adjacent source contexts P0x1dad and P0x15ba are recorded without assigning a native P to this head.
Compared xframe199 heads:B31409/P0x13f6,B30386/P0x130b,B30329/P0x130f. Full compact observations and examples are in instruction-evidence.json; the complete capture and loop-heads.json remain under /workspaces/kprog-raw/xframe201/.

Counts on landed source: Tetragon named0/33 ->0/33; Tracee named0/19 ->0/19. No acceptance gain is claimed while this candidate is unlanded.
Exact next step: after PID1813625 ends, read generation.exit, load.exit and load.json. If the pipeline produced a refusal, read only verdict-summary.log and map its first refusal to P from the generated source; record the candidate frames and processed count, then wt.sh drop xframe202. If accepted, wt.sh land xframe202, then record the landed commit and application count gain. If retained/busy, preserve its indexed state without a new load; handle only the missing step. Do not regenerate, repeat the capture, repeat a claim, or repeat an indexed verdict load. Worktree /var/tmp/kprog-worktrees/kprog-xframe202 created about17:06Z must be landed or dropped before20:06Z (3h TTL). xframe200 and xframe201 are already saved and dropped.
Blocker: the running generation is the only remaining dependency. No session waits for it.
