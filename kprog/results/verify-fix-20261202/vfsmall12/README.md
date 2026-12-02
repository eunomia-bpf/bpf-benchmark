# Stack-group native read sites, 2026-12-02

All six retained stack-group native entries contain a direct memory read through
the result of bpf_get_current_task. native-sites.json records the selected entry,
frozen native object hash, helper relocation and following native instruction
window for each program. The disassembly was restricted to each requested entry.
The five Tracee entries read task flags at offset 0x2c. event_execve reads through
the legacy helper's result at several task-field offsets.

helper-contract.json records the current kernel source and commit. Its legacy
helper return contract is RET_INTEGER. A sign test on that scalar leaves it a
scalar for the stock checker; it supplies no typed pointer for these reads.
These P-side operations remain present independently of the B frame-size
refusals. The generator's auxiliary frame representation remains a separate
compiler issue. Accepting these particular P objects still requires representing
their legacy scalar-return helper and raw reads faithfully.

The queued cell-selection candidate was stopped before generation after these
native sites and the stock helper contract were identified. No production hunk
was applied by this task. The inherited typed-guard trial remains owned by its
existing window script, which restores its four files on exit. Its retained
optimized IR has 14 allocas, 90,015 PHI nodes and 80,271 branch instructions.
typed-guard-ir.json records that artifact's counts. cells-diagnostic.json records
the existing analysis: 35 scalar-only cells, nine scalar/map-value cells and one
scalar/context cell; every instruction has a constant native RSP offset.

counts.tsv retains the 388-program census from 66570b3f89, receipt 178c9dc880:
94 accepted. Its unchanged columns report the retained census, with no new
loads in this record. The native P objects and stock checker are unchanged.
Raw diagnostic scripts and the stopped candidate remain under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall12/.
