# Verification verdict followed by native P

Following the verification-only 2026-11-30T00:41Z order and operator's words
recorded in `todo.md:22` and `user-instruction.md:405-406`: verification supplies
a verdict; then the submitted native P runs. No performance test belongs here.

The registered service instead compiled the checked simulator to native after
B passed, changing the program sent through the execution path. Remove that
branch and its unused native-simulator compiler/layout CLI options. Preserve
the existing original-P loader and the `b_generated` / `b_stock_passed` verdicts.
`execution_path: checked-sim-c` remains the existing label for a successful
C-generated B verdict, not an indication that the simulator executes. Evaluation
after a rejected B retains its existing failure record and original-P route.

`make -f kprog/results/verification-native-p-20261130/Makefile control` runs real
XDP and TC kernel/service controls on CPUs 16-19 under image SH. It reuses the
canonical trusted-native object, client, module and loader. The client calls
BPF_PROG_TEST_RUN and requires native retval 2; the archive must also show a
successful actual B verification followed by original-P `load-direct`, without
native-simulator compilation. This catches the wrong execution branch.

The last built x86 kernel is used for this routing regression. This is neither
raised-limit acceptance nor six-app coverage; the requested stack increase is
currently blocked by the stock kernel's six-bit stack-history representation.

First control 2926472 exited 1 before a submission: the client could not find
`native-link` in the host-root guest, although the service had its explicit CLI
path. The service registered and archived zero requests; TC was not reached.
`control-first-failure.json` preserves this setup failure. Pass the existing
`BPFREJIT_NATIVE_LINK_BINARY` to the client, then retry in a fresh raw directory.

Retry 2927807 completed at 01:14:40Z with Make exit 0. Both actual XDP and TC
controls passed: real verifier IDs 6/15, native installed IDs 9/18, successful
`load-direct` receipts with `b_stock_passed: true`, and the client executed P
with TEST_RUN retval 2. No checked-native simulator was compiled. Exact client
output, receipts and nested service evidence are committed in `control-passed/`.
These are routing/correctness results on the last built kernel, not new-limit
acceptance or six-app coverage. Source `af28a8bb8`, fixture correction `ebfc2b888`.
