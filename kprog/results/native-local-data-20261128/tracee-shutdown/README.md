The `local-data-usage` check on image `4ac11a36f634` has an incomplete
Tracee console result. Its controller correctly keeps `functional_pass=false`.
The application file under `corpus/results/x86_kvm_corpus_20261128_220443_228355`
records `status=ok`: both seven-stressor workloads returned 0, with durations
10.041487955 and 10.035427926 seconds. The shim records 169 native replacements,
zero native-load failures, and native IDs for all 66 programs with measured
post-phase activity. `diagnosis.json` retains the counters and workload output.

The panic is at guest uptime 338.232455, after the workload windows
101.803742–111.850347 and 288.821517–298.864933. The first stack return is
`netfs_unbuffered_write+0x2a7`, followed by the netfs write iterator and the loop
device worker. The sole kernel's disassembly shows the preceding call at
`+0x2a2` through RAX, loaded from request offset `0xb0`. `addr2line` maps this
call to `stream->prepare_write(subreq)` in `fs/netfs/direct_write.c:189`.
RAX is zero; RDI equals RBP (the subrequest), R12 equals RBX plus `0x90`
(the stream), and R13 equals RBP plus `0x88` (the subrequest flags). The ordinary
preparation path checks for a null callback; this retry path calls it directly.

This identifies a kernel callback as the immediate null target. There is no
native program frame in the recorded stack. Earlier corruption cannot be
excluded from a stack alone, but this panic supplies no demonstrated helper-slot
or data-map binding defect to patch. The existing frozen kernel and compiler
remain unchanged. The interrupted stdout omitted `artifact_run_dir`; the raw
application files remain available through the observer's recorded run path.

`closed-check.tar.zst.part-*` preserves the complete closed check, all six
observed corpus runs, console observations, and parent image/check receipts.
`archive-files.txt` lists its members. Streaming decompression followed by
`tar -df -` compared every archived member to its original and exited 0.
Original raw files were retained.

At 22:31:31Z the published archive parts and member list were compared byte
for byte against commit `e278bc76e`, then the archive was compared against every
original again with `tar -df -` (exit 0). The 6,449 exact duplicate files were
then retired: 803,359,165 logical bytes and 823,054,336 allocated bytes.
`duplicate-retirement.json` records the operation. The archive retains all
original paths and contents; the running retry's output was untouched.

The existing committed `check_x86.py` recipe started a new detached frozen
six-app check at 22:23:30Z, PID 1746877, on the same image and host CPUs 8–15.
Its controller is `core-header-route-20261128/x86-check-usage-retry-controller.json`;
its parent log is `/workspaces/kprog-raw/perf/usage-retry-job-20261128.log`.
It uses the frozen default workload, samples, stats, app order and guest entry.
The preliminary `make -n check` encountered missing log directories because
GNU make executes recipe lines containing recursive make even in dry-run mode;
it launched no guest. The actual check recipe created its own output directory
and launched successfully. Full timing remains coordinator-owned after the
functional outcome is collected.
