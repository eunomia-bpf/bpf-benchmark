# Teardown boundary for the 00:41Z verification order

The retained CHUNK ENOENT analysis is
[`verified-load-failures-20261129`](../verified-load-failures-20261129/README.md).
The following source locations explain why draining the service after application
exit does not suffice. These are observations of current source, not a new run.

- `corpus/driver.py:801-806` enters its final teardown and calls `runner.stop()`.
- `runner/libs/app_runners/tracee.py:315-320` calls `session.close()`.
- `runner/libs/agent.py:68-80` sends SIGINT, waits, then SIGTERM, waits, then kills
  the application. The configured Tracee stop allowance is 300 seconds.
- `kprog/libnativeloader/src/native_loader_trusted.cpp:2450-2471` owns the
  submission file descriptor and waits for COMPLETE, retrying EINTR. It has no
  elapsed-time cutoff there. Application termination nevertheless closes its fd.
- `kinsn/module/include/native_lab_trusted.h:540-545` marks the submitting
  owner's request abandoned on release. A later service CHUNK can then fail.
- `kprog/trusted_service.py:349-364` waits on the worker request lock before
  terminating the service, but only after `subprocess.run(args.run)` returns.
  It preserves terminal evidence, not the already-exited application's owner fd.

The explicit cancellation boundary therefore sits in the frozen framework. It
was reported to the coordinator in shared COORDINATION.md on 2026-11-30. A fix
inside kprog must keep the application/submission alive before that boundary;
extending the supervisor's final worker drain would address the wrong lifetime.
No framework or lifecycle setting is changed by this record.

Kernel selftest sources already identify two expectations tied to the old limit:
`verifier_stack_ptr.c::stack_check_size_gt_512` expects an invalid stack write at
-520; `stack_check_size_512_with_may_goto` expects a 520-byte stack-size refusal.
The JIT variant `stack_check_size_512_with_may_goto_jit` has a different expected
outcome. Keep these tests and their original annotations when reporting results
under the raised configuration; this is an initial shortlist, not a full census.
