# Release-bound lifetime candidate

Candidate `8884277d3e` restores `aaeeed4b20` and ends the lower release-bound lifetime before the ordered byte-input loop. Private tag storage is disjoint from byte-input reads and arena byte storage. The 61 focused semantic tests pass, including the exhaustive clipped-interval release test. The candidate remains unlanded.

The baseline object has 52 spill slots and a 592-byte direct frame. Further existing lifetime reuse and subword packing each change zero cells; the repacked object remains 592 bytes and 156,682 instructions. Conservative liveness gives 68 eligible cells distinct colors and peaks in `bb.3975..loopexit959934`, whose source instruction is P0x64c. The baseline first excess access remains B280/P0x4c, with the deepest access B58511/P0x628. These are compiler frame measurements and carry no stock-checker verdict.

Generation for the new candidate is detached under process group 194013 with outputs under `/workspaces/kprog-raw/atetframe204/`. Its driver will write frame measurements and a retained-object comparison. No claim or load has been made. `result.md` records the exact continuation and the worktree deadline.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. B at `8d967d155b` retains its refusal at B159438/P0x1590 after 16,777,217 processed instructions; its verification source remains `c65d03ba6587a59916d4e33853e8757c12664b10`. There is no new checker verdict in this receipt.
