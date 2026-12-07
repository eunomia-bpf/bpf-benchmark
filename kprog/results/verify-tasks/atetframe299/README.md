atetframe299: first verdict for post-BZEDvA B at 2dd8bc3f02.

State: saved-and-dropped-pending-step; blocker: collect.log exit 1.
The predecessor generated the candidate successfully and stopped in preparation before any comparison or load. Its optional native_counter_sites metadata was derived from removed compiler intermediates. This continuation reuses the clean-source B, restores the candidate chain, retains the 472-byte frame check, compares with the retained 9c027358b2 B and obtains one shared-index reservation. No generation, claim or stock-checker load from the predecessor is repeated.

Original production chain: 8a02f96a8e; 56f81a11b8; 2dd8bc3f02.
Restored production commits (landed only when State says landed):
4e4d8df05769cacb333f4b087a346c7e007ebb4b
c0262b1c5df667908c8495b7bcf30e78dd1b30ac
3b57ec40ad2a7e8349a813b183073608ea4b8073
Design basis: kprog/docs/design.md: faithful target-ISA interpreter specialized to P, without inserted runtime checks.
Validation: three focused native-counter tests pass after restoration; predecessor focused suite 41 tests and 32776 ordered-overlap cases pass. Relevant target-compiler and verification sources match the original candidate. Candidate B: 223929 instructions, deepest direct frame access 472 bytes. The standard checker determines the final frame verdict.
Verification-tool commit: f55068655d978551b0ed876817f976d2fa2e3992. The claim reserves one first load; comparison records a different relocation in .relkprobe/trusted. The Spark guest has 16 GiB, outside the generation memory limit.

Verdict: The first load is queued through the Spark relay; no verdict recorded yet.
Retained before: B at 9c027358b2 refused after 16777217 processed instructions at B26141 / P0x1968; frame 472 bytes; most-visited loop P0x1984-P0x1994, 180 visits. This verdict stays with that B.

Named application counts: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Exact next step: Collect /workspaces/kprog-raw/atetframe299/atetframe299-001-result.tar.gz when available, run collect.py once, map-verdict.py and loop-evidence.py, then land the restored candidate only on acceptance; otherwise save and drop it. Do not repeat the existing claim or dispatch another load. The detached completion owns this step while its PID is running.
Background PIDs: {"completion": "1377760", "load-server": "1375795"}.
Expected finish: Spark relay dispatch plus one guest load, normally within 15 minutes; detached completion deadline 25 minutes after launch. Its durable output is /workspaces/kprog-raw/atetframe299/complete.json. A deadline without output preserves the reservation and upload server for later collection.
Raw output: /workspaces/kprog-raw/atetframe299; candidate B retained at /workspaces/kprog-raw/atetframe296/gen.
