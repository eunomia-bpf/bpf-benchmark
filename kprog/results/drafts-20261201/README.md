# Uncommitted drafts in the shared tree, 2026-12-01

## kprog/units/run_units.py (committed)
Written about 11:53Z by the prefill worker. Adds `collect-x86` (units from x86 corpus
runs, P mapped to the arm64 P with the same global function set), `collect-arm64`
reading copied evidence (native.sha256 + objects/), a `key` subcommand that computes the
post cache key in-process, and `run --clang/--native-link` options; `unit_env` is shared
by `key` and `run`. Checks: `python3 -I -m py_compile` passes, `run_units.py key --help`
parses, kprog/test/test_post_cache_key.py runs 4 tests OK. Committed as is
(freeze-open.tsv rows for kprog/units/run_units.py are current until 2026-12-02).

## kprog/test/native_load_fault/ (saved as patch, restored from HEAD)
Six modified files (+232 -48) and an untracked path_probe.bpf.c, last committed 2026-11-21
(0556b28f5c). The draft retargets guest.py to the current kprog-ck base (verified-loader,
verified-module), adds fixture forms (NARROW CMOV COMPARE PUSH CHAIN POP MEMCPY), a
current/legacy verifier-path probe and guest/guest-nosmap make targets. COORDINATION.md
(2026-11-27, LANE PERF) names it as peer WIP, with no later mention.
Check: recovery_host.c from the draft builds and passes on the host
("x86 read recovery routes and external copies: OK (1173 cases)"); guest.py compiles.
The guest part needs a booted guest and the kernel build tree (path_probe.bpf.c needs the
generated vmlinux.h), which this task does not allow, and kprog/test/native_load_fault has
no row in freeze-open.tsv, so the hook would refuse the additions. Not committed:
patch saved at /workspaces/kprog-raw/drafts/native_load_fault-20261121.patch and
path_probe.bpf.c at /workspaces/kprog-raw/drafts/native_load_fault-20261121-path_probe.bpf.c;
the tracked files were restored from HEAD and the untracked file removed.
