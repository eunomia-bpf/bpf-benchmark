atetframe363: bounded scalar stack-release group induction.

State: candidate committed; generation and completion driver running.

Read the completed atetframe361 capture; zero new captures. Release sites P0x1950 and P0x195c remain present, with 21052 and 18673 captured visits. The three heaviest loop targets are B83564/P0x1950 (308 visits), B83954/P0x195c (284), and B83559/P0x1950 (154). These are negative-jump targets ranked within the retained capture buffer; presence in that set alone does not establish a natural loop.

At B83564, R10 has 83 printed forms and R0 84, which normalize to fp0 and zero after reference IDs are removed. At B83954, R10 has 71 forms and R0 72, again fp0 and zero. At B83559, R0 has 154 iterator-memory identity forms and R1 83 printed scalar forms with interval 0..0xffffffff. No differing stack slots were printed. The capture records annotations at the target or preceding state record; omitted values are not reconstructed.

Restored the saved 19-commit chain onto current master. Production commits: 65ad812f1a opens the two paths with the measured evidence; b5a19a86aa replaces numeric iterator references with bounded scalar group induction. Clipped endpoints bound the count by ceil(STACK_BYTES/8). The ordered byte reads, clipping, tag clearing, native registers, exits and NZCV retain their semantics. Design validation step 2 specializes the faithful interpreter into B for stock checking. Both existing stack-release byte-semantics tests pass.

Generate only post-BZEDvA, with one process on CPUs 8-19 under the generation-only 6 GiB limit. Compare against the retained 77f7336f63 B by bsame.py printed word, then use vindex claim. Only a changed B reserved by this call is loaded, once, with a 16 GiB Spark guest outside that limit and a rounded call chain at most 512 B. Verification-tool commit: a8a175f07dfddceb184ddb70209e77c37ac75ac2.

Retained B at 77f7336f63 remains refused: processed 16777217, first refusal B89571/P0x1974, direct and rounded frames 416 B.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Background PIDs: {"generate": "2023105", "next-completion": "2024456"}. Expected generation and load finish by approximately 21:35Z on 2026-12-07 (estimate). Raw output: /workspaces/kprog-raw/atetframe363; completion is next-completion.done, next-decision.json and next-instruction-evidence.json. Remote output: /home/yunwei37/kprog-verify/atetframe363-next; relay request atetframe363-2.sh. Transfer address is recorded in transfer.json.

Exact next step: Read next-completion.done and completion-state.json after the existing driver exits. The driver records frames, compares B by the printed word, stops at retained or busy claims, loads a reserved changed B once, and lands a gain or saves and removes the worktree. If next-error.txt exists, resume only its first incomplete step using the existing B, claim and load output. Do not regenerate or repeat completed loads.

Blockers: no external blocker recorded; any incomplete step and live process is recorded above.
