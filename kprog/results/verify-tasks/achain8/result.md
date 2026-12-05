# achain8 continuation

Retained verdict: refused at B21192 after 21,486 processed instructions, stack depth 504; no reload. Named arm64 Tracee cohort remains 0/1 accepted. See kprog/results/verify-tasks/achain8/README.md for the measured partial-write interval loss.

Candidate production commits (not landed): 774df4ac76, 4c50b016f4, on the existing achain6 worktree. Four focused packing checks pass. Preserve the worktree while its generation process is running.

Generation started 2026-12-05T13:24:19Z: shell PID 895008; initial worker PID 895011. Expected completion about 2026-12-05T13:27Z (earlier generation took 116.9 seconds). Outputs: /workspaces/kprog-raw/achain8/generate.log, generate.rc, candidate/arm64_qemu_corpus_19700101_000002_713901-post-pG39bL/gen.json. Scratch: /var/tmp/kprog-tmp/achain8/generated. Generation script: /workspaces/kprog-raw/achain8/generate.sh.

Exact next step: read generate.rc and candidate gen.json. If generated, compare candidate trusted_arm64.bpf.o against retained-record.json's B using coordinator/tools/bsame.py. Preserve the retained verdict with zero loads if same. For a different B, use vindex request_context with candidate artifacts and /workspaces/kprog-raw/achain6/candidate-context.json globals/inner shapes, then vindex claim; stop on exit 0 or 3, correct errors on exit 2. On exit 1 package and load once through the Spark arm64 KVM path from /workspaces/kprog-raw/achain6/prepare.py and load.py, using fresh achain8 paths and host transfer port. The old achain6 transfer server was stopped; start only a new task-owned server. Use Windows OpenSSH for Spark transfer and execution. Add the verdict with vindex add and commit the updated receipt. On gain, run wt.sh land achain6, preserving all candidate commits. On another refusal, start from vlog.py and the measured instruction; if the new layout exceeds 512 bytes, inspect the guard's surviving padding candidate and frame allocation. No performance work.

Generation is the current dependency. There is no new candidate verdict or landing yet.
