# aframe287: completed scalar capture candidate collection

Request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r (Tracee).
Candidate source: 29c9868d7edc0fc95520304028e5998b517db7c3, following the 27 commits listed in candidate-commits.txt. No production change landed.

The aframe286 first load completed on Spark with a 16 GiB guest. bsame.py reported different B before claim exit 1 reserved its first load. Collection had stopped on its accepted/refused assertion. This receipt completes collection without another claim or load, records the actual load-error through vindex add, and releases the claim. The indexed observation names aframe286, which performed the attempt. There was no stock-checker execution, processed count, refusal instruction or P mapping for this attempt.

libbpf rejected BTF type 18, FUNC trusted_arm64_arm64_sim_xdp.native_region: prototype reference 32764 exceeds the 67-type table. Final IR metadata !660103 is a DISubroutineType with empty types !660104 = !{}. The final helper still takes one capture pointer. Its debug subprogram !911807 retains that empty prototype. instruction-evidence.json records the emitted table and retained IR identities. The relation between the empty prototype and LLVM's erroneous emitted reference needs a focused metadata repair; no runtime semantics were changed here.

Fresh generated IR frame measurement: greedy entry 496 B, helper 16 B, rounded call chain 512 + 32 = 544 B, against a 512 B limit. The predecessor's separate retained-IR scalar diagnostic measured 472/16 B, rounded chain 512 B. The fresh final helper signature has one capture pointer, so the diagnostic scalar-argument result is not present in this generated B.

The earlier retained aframe246 B remains refused: B36012, processed=16777217, stack=464+40, as summarized by vlog.py. That recorded verdict is preserved with its B. The new candidate's load-error is not a checker refusal or an acceptance.

Counts in counts.tsv are carried forward, without regeneration of accepted requests or a census. Tracee 140/169 and arm64 264/349 remain unchanged; named request 0/1. Only this named B was attempted. The transferred verify_guest.py identity is in spark-identity.json; the candidate-source identity is in gen.json.

Cleanup: stopped completed transfer server PID 1202545. Both task worktrees were saved and removed using wt.sh drop. The 27 candidate commits and predecessor patch files remain under /workspaces/kprog-raw/worktrees-saved/kprog-aframe286-20261207T061150Z/. Full generation, load logs and B remain under /workspaces/kprog-raw/aframe286/. No background jobs remain for this task.

Next step: restore the saved 27 candidates in a fresh task worktree; open affected frozen paths with current evidence rows; repair outlined helper debug prototypes to describe their actual function signatures; diagnose why --scalar-capture leaves the freshly generated capture-pointer helper unchanged and preserve its scalar fields through final lowering. Generate this request from the repaired source, verify the rounded chain is at most 512 B, compare with bsame.py, claim and load a changed B once in a 16 GiB guest. Land only after the named request gains. The present blocker is the pre-checker BTF load error; the measured fresh call chain also exceeds the frame limit.
