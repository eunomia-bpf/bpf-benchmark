# Interrupted verification queue (2026-11-30)

Verification only. The performance reference remains d29537538491; no timing,
compiler tuning, benchmark setting, kernel or runtime source changes are made here.
`python3 kprog/results/verification-queue-20261130/collect.py` collects retained
service records and disassembles cached native templates without executing them.

Tetragon stopped with Make rc 2 / checked-corpus Error 255. The guest reports an
instruction-fetch fault at RIP 0, CPU 2, PID 2116 (`python3`), uptime 3395.985487.
Its console is truncated immediately after RIP/Code; there are no registers,
return address, call trace or installed-memory bytes. The faulting program and
whether a verified P faulted are **unknown**. It is not a successful verification
run, and the absence of a recorded zero helper is not proof of safety.

Five service requests completed: event_exit_acct_process (source 330, B 333,
native 336) and event_exit_disassociate_ctty (337/340/343) passed B; the three
subsequent original native programs event_wake_up_new_task (344/349), execve_send
(350/355) and execve_rate (356/361) installed after B refusal. Request 6,
event_execve, has an incomplete generation directory and no B object, verify
output or native-install receipt. The crash occurred during application post-start,
while that generation was unfinished, after the five earlier installs. This
identifies the queue stage, not the faulting execution stage or caller.

All five retained link plans contain nonzero helper addresses, lookup targets,
required per-CPU bases and map-operation targets. Zero `maps[].addr` entries and
unresolved CALL displacements in cached blobs are relocation placeholders;
map-patches and relocation records travel with the templates. The final patched
image was not captured. `outcome.json` retains exact plans, maps, hashes and counts;
the original five archives and queue logs are preserved byte-for-byte here.

The previously reverted ordinary-loader kallsyms initialization fix 0b73fa47f
is **not reapplied**. The service starts a fresh trusted-native-loader process
for each verify/load-direct phase; native_loader.cpp:3419 selects load_checked,
which uses the trusted loader's symbol table. The captured nonzero targets do
not support attributing this fault to the ordinary-loader race. A later relocation
or lifetime defect is not excluded; the captured console cannot settle it.

Tracee's rc 2 is an output-directory setup failure from `install -d` before guest
or application startup, not a verifier rejection or native-program fault. Its
tracee.log retains the exact missing-directory messages.
