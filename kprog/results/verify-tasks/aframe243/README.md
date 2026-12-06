Counted-copy coordinate and iterator candidate

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate: 3af5bae467188f6adb548505e96c2c628a790695 — Combine counted-copy coordinates and native loop exits.
Saved aframe235 chain restored together on master base 2b75be013c; candidate remains unlanded until a named acceptance. Worktree state: active. Verification-tool source: 3af5bae467188f6adb548505e96c2c628a790695; kernel, checker binary, native P and map context remain the retained inputs.

Read the aframe242 full-run counters once and independently checked their totals and index range: {"counted_visits": 16777217, "distinct": 25350, "helper_entry": 35915, "helper_visits": 4148745, "instruction_slots": 36002, "sequence_gaps": 0, "zero_visit_slots": 10652}. Every one of 36002 instruction slots is represented by a count or explicit zero; 25350 were visited. The sequence covers 0..16777216 with zero gaps. The sole copy helper accounts for 4148745 visits. Leading source groups: iterator 1037444, destination write 786075, result packing 661661, helper entry 462558, cleanup return 241923, address/fault choice 197470, byte initialization 189608. instruction-evidence.json preserves the mapped sites and source groups. The predecessor B at 141536d225 keeps its indexed refusal at B28937, processed 16777217, frames 464+32 B.

One joint candidate combines the native bound and two boolean modes into one scalar argument, uses exactly the native iterator extent, and carries one packed exit result through common cleanup. This removes separate mode arguments and the per-iteration bound comparison while preserving every read, write, independent fault choice and native return. All three callers encode the same length/address/count contract. No native check or refusal is added. This follows design.md's faithful specialized interpreter sentence. Frozen-path openings cite the full-run instruction evidence.

Validation: PASS 393216 bound, scalar-address, fault-choice and exit-mode differential cases. Python and generation-shell syntax passed. Differential cases cover all bounds 0..4095, both scalar/address modes, both return modes, six bases including wraparound and low-address boundaries, and four read/fault fixtures; return values, read counts, fault-choice counts and every destination byte match. The stock checker's single new-B load establishes compiled frames and its own verdict.

Current candidate statuses: {}.
Comparison and reservation: {}.
Checker summary: pending generation and first changed-B load.
Counts before -> retained after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application totals are supplied census values plus a named landed gain; no census was run.

Exact next step: Read finish.done, finish-error.txt, records.json and generate.rc. The finite driver collects the single changed B, adds its indexed verdict, lands only a named acceptance or saves/drops the candidate otherwise, then commits this receipt. If collection stops, read relay aframe243-1 and /home/yunwei37/kprog-verify/aframe243/worker.log; recover only the existing job/output, without dispatching another load.
Workspace PIDs: {"finish": "387137", "generate": "383935", "server": "387136"}. Raw output: /workspaces/kprog-raw/aframe243/. Expected archive: /workspaces/kprog-raw/aframe243/aframe243-000-result.tar.gz. Relay: spark-relay/res/aframe243-1.out and .rc. Remote PID/log: /home/yunwei37/kprog-verify/aframe243/worker.pid and worker.log. Transfer server: 10.42.1.20:20243. Generation normally takes 5-10 minutes; relay and load add 5-10 minutes. The finite driver has a 25-minute deadline and stops only this task's server after collection. Generation alone has the 6 GiB address-space limit; the guest has 16 GiB outside that limit.
Blocker: none; asynchronous generation/load collection if still pending.
