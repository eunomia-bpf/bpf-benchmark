# Arm64 remaining-value recurrence

Candidate 31c304cfb3e8b5c33f190095aae9e005e4af9715, based on 5393b3f0ca. This candidate restores the retained byte-width fill and bounded-copy variant from ajump11 and writes the iterator-selected exact remaining value back into its source-proven zero-extended scalar register. The subsequent subtraction and joined comparison share that selected representation. The selected value equals the incoming low word; source facts bound the register by UINT32_MAX and exclude stack aliases. Original comparison flags, 32-bit arithmetic, filled bytes and exits are preserved. Design validation step 2 specifies a faithful interpreter specialized to P.

Retained named Tracee verdicts: accepted 0/2 -> 0/2, refused 2/2 -> 2/2. Two newly generated candidate verdicts are pending. Production changes landed: none. Other applications were outside this task.

Validation completed: Python compilation, git diff --check and source mapping. The post-zxoS6w P 0xd70 comparison contains one canonical register write. Instruction evidence records the earlier 2,516 distinct fp-16 intervals and this session's UINT32_MAX source facts. New B generation uses the task worktree's gen.py with two workers on CPUs 8-19, each generation process limited to 6 GiB. Loads run outside that limit.

Raw outputs: /workspaces/kprog-raw/ajump12/. generate-v1.sh invokes driver-v1.py prepare after generation, compares with the latest indexed retained B using bsame.py, reuses same B and index matches, claims each different B once, and packages only claimed objects. Spark1 load-v1.py consumes jobs-v1.json in a 16 GiB KVM guest with two per-program load workers. server-v1.py collects returned archives through driver-v1.py collect, which records actual verdicts with vindex add. Source and verify commits are 31c304cfb3e8b5c33f190095aae9e005e4af9715.

The candidate remains committed in /var/tmp/kprog-worktrees/kprog-ajump12. Its source commit is unlanded pending the named requests' verdicts.
