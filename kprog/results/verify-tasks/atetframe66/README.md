# Tetragon immediate spill-source provenance

Candidate `06450c92b6` adds literal-source nodes for `STD_imm` and `STW_imm` in physical spill provenance. Each node retains its defining block for control dependencies. Register-source dependencies retain their classification. This follows the faithful-interpreter requirement in `kprog/docs/design.md`, before the standard static checker.

The preceding candidate `be073653d8` ended generation with exit 1 after 327.9 seconds. `physical_spill_provenance` at line 5710 indexed a missing register match for an immediate spill store. Generation stopped before comparison, claim, or load. The traceback and command record are retained in `predecessor-generation.log`.

Eight focused checks passed: immediate values 0, -1 and 42 at both store widths; constant-register and undefined entry-register sources. The immediate instructions remain present in the transformed MIR. `immediate-spill-checks.json` records each classification.

Tetragon named request `post-BZEDvA`: retained acceptance 0/1 before and 0/1 after; the new candidate is pending. The frame group remains 0/16. Other applications have no generation or load in this task. B at `8630d60224` retains its recorded refusal.

The generation process has a 6 GiB limit. Guest loads run outside that limit. The prepared driver compares with the retained object using `bsame.py`, claims only different objects, loads only a reserved object, and records its first verdict. Loads use verification source `c65d03ba6587a59916d4e33853e8757c12664b10`.

Generation PID 215784, collection driver PID 215785, HTTP server PID 215783 (port 19566). Raw outputs are `/workspaces/kprog-raw/atetframe66/{generate.rc,finish.rc,load-results.json,vlog.txt}`. Expected generation finish is approximately 2026-12-06 01:20 UTC; the Spark relay and load follow. The old HTTP server PID 202132 was stopped after matching its command line. No comparison, claim or load has been repeated.

The active task worktree is `/var/tmp/kprog-worktrees/kprog-atetframe64`, created approximately 00:48 UTC and subject to the 03:48 UTC TTL deadline. Its committed candidate stack remains available for collection. No production commit has landed.

Next: collect the candidate generation and driver outputs. On a new refusal, map its first instruction to P, preserve the verdict, save and drop the worktree. On a gain, land `atetframe64` and then process the remaining frame-group requests without retained acceptance, reconciling `post-JJoagQ` with the separate `atetframe63` task. If generation fails, inspect its first traceback and continue at that measured cause. Stop PID 215783 after exact command-line verification once collection is complete.
