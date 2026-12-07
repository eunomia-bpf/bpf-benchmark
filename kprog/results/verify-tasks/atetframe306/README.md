atetframe306: first load of post-BZEDvA at b6576fdb1a.

Candidate production commit (saved, unlanded): b6576fdb1a62773cdb23c985eac07ca689953d86 Preserve the invariant native word-copy bound at comparisons.
Reused the generated B from atetframe303; generation count in this task: 0. Its object SHA256 is 140317c679cf75120d602c7c90b7fce6c8ed2933440728f24651526e46ee754a, with 223,931 instructions and deepest direct frame access -472 bytes; no direct access exceeds 512 bytes. The optional native_counter_sites field is absent and recorded as absent.

Compared with B at 2dd8bc3f028f8affcc7f849010e90a53a7b0dc05 using bsame.py: different (relocation section .relkprobe/trusted). The retained prior verdict is refused at the processing limit: 16,777,217 processed, B25988 / P0x195c. Its verdict remains indexed. The candidate mapping at B25988 is also P0x195c.
The candidate claim exits 1 (reserved by atetframe306). One first load is submitted; no repeated claim or load. Verification-tool source: f55068655d978551b0ed876817f976d2fa2e3992. Input archive and member checksums are in atetframe306-001-identity.json. Existing eight focused semantic suites at atetframe303 retain their passing results.

Current state: Spark relay request submitted, guest verdict pending. No production change landed in this task.
Named application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.

Exact next step: read spark-relay/res/atetframe306-1.out and .rc, then /workspaces/kprog-raw/atetframe306/atetframe306-001-result.tar.gz. Once that archive exists, run collect.py once to validate identities, index the verdict and save the vlog summary, then map-verdict.py and loop-evidence.py. Do not claim or load B again. On acceptance restore b6576fdb1a in a fresh atetframe306 continuation worktree with current freeze-open evidence and land. On refusal record its processed count, first instruction/P mapping and most-visited loop next to prior B25988/P0x195c; then change the measured loop value with native arithmetic, flags, memory order and stack semantics preserved.

Background: transfer server PID 1416552, /workspaces/kprog-raw/atetframe306/load-server.py; endpoint http://10.42.1.20:57306/. Spark request /workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/atetframe306-1.sh launches /home/yunwei37/kprog-verify/atetframe306/load.py on spark1; Spark worker PID will appear in the relay response and /home/yunwei37/kprog-verify/atetframe306/worker.pid. Expected result: within 20 minutes after relay pickup. Server remains available for result upload. Raw evidence and scripts: /workspaces/kprog-raw/atetframe306/.
