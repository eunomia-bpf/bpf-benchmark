# Arm64 range cohort frame boundary

Both representatives post-3JT6pR and post-7d0EC6 generated successfully at 19ceb00a96. bsame reports different objects from retained d41aeaec92. Each object has a 616-byte caller frame, no helper, and a rounded frame requirement of 640 bytes. Their first deepest-frame accesses are B6148 (load) and B6337 (store), each at fp-616. frame-evidence.json records the object paths, comparisons and offsets. These generated objects received no load and no new stock-checker verdict.

Retained d41aeaec92 objects have a 424-byte caller and a 32-byte helper, rounded together to 480 bytes. The current loop is inline. Candidate 44d4b3c3204c01e5599a9bbba84889d6e7885612 changes the existing arm64_sim_bpf_copy_scalar8 definition from always-inline to noinline without changing its body, arguments, byte writes or return values. It retains arange64's independent destination tag cell and source-certified interval expressions. It adds no helper implementation and leaves the standard checker unchanged.

This session's production change is one addition and one deletion; the required freeze-evidence record adds one line. git diff --check passed and the pre-commit hook passed. No tests were added. Full generation and comparison are running from this committed worktree. The generated-bytecode frame result for the new candidate is pending.

Named cohort accepted/total: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. Representative accepted/total: Tetragon 0/2 -> 0/2. New indexed loads: zero. Neither production candidate has landed. Existing indexed verdicts remain attached to their objects and commits. The other nineteen requests have not been generated in this step.

Raw output: /workspaces/kprog-raw/arange65/. Generation runs two workers on lab CPUs 8-19, with the 6 GiB generation limit. No guest process was started. The generation/comparison driver writes generation-exit.txt, comparison-exit.txt, candidate-comparison.json, comparison.log and pipeline.done. jobs.json records the process identity and estimated completion.
