# Remaining frame allocation evidence

Candidate and verification source: 425841821f5b7b342f94a88f6e57fc4699c3d834. The generation/load pipeline finished at 2026-12-05T20:10:56Z. Both named requests generated successfully and compared different against their retained B using bsame.py.

- post-fg2gAp: reserved, loaded once by the completed pipeline, indexed refused at B128628; processed 212189; recorded stack depth 512 B; an 8-byte write at offset -520.
- post-vGBOlO: retained-index refused with the same indexed B/context digest, zero additional loads.
- This session performed zero generation runs and zero loads. The previous verdict at a791050cb3 remains recorded separately.

Read the predecessor frame-probe.log without rerunning it: machine verification exited 0 and selected a 520 B frame. The saved baseline diagnostic snapshot has 65 cells, with source slot341 at -520 and three references. After early selection reconstruction it still has 65 cells; source slot362 occupies -520 with five references in bb.21528, bb.21696, bb.194163, bb.195090 and bb.195091. Snapshot instruction references are in evidence.json; executable identity between these diagnostic snapshots and the newly generated B was not compared.

Inherited accepted/total counts before -> after, with no new census:
- copy/fill: 33/43 -> 33/43
- x86 Tracee: 7/8 -> 7/8
- x86 Tetragon: 0/2 -> 0/2
- arm64 Tracee: 26/31 -> 26/31
- arm64 Tetragon: 0/2 -> 0/2

No production change landed. The six candidate commits, ending at 425841821f, were saved and copyhelper75 was dropped at 2026-12-05T20:38:05Z, before its 22:50Z TTL. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper75-20261205T203805Z. Removed predecessor compiler scratch /var/tmp/kprog-tmp/copyhelper77 after extracting its evidence; raw files and the copyhelper75 diagnostic snapshots remain.

Raw evidence: /workspaces/kprog-raw/copyhelper77/{frame-probe.log,frame_probe.py,evidence.json,checker-summary.txt,worktree-drop.log}. Pipeline and indexed logs: /workspaces/kprog-raw/copyhelper75/{pipeline.log,gen-x86/,loads-post-fg2gAp/,load-decisions-post-*.json}. No background jobs remain for this task.

Exact next step: recover the six saved candidate commits in the next authorized task checkout. Recover the diagnostic MIR from /workspaces/kprog-raw/copyhelper75/program.before.mir.gz and apply the saved early-selection probe. Analyze source slot362 definitions and live ranges at the five recorded blocks before attempting another frame reduction; removing slot341 alone retained 65 cells. Any subsequent changed B needs its own bsame comparison and first indexed verdict. The outstanding cause is the remaining 8 B beyond the 512 B frame bound.
