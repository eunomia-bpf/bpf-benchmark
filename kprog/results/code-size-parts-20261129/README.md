# Native and JIT code-size parts

Follow coordinator2026-11-29T12:17Z under todo section0's2026-11-28T15:52Z block. This is measurement from existing captures only. Production code, compiler flags, images and the frozen benchmark remain unchanged.

The first step selects each application's hottest measured program by post-phase BPF time, retaining the complete original/native paired-load ledger and post counters. x86 uses the exact4ac functional archive behind57f4600c0. Its archived cache blobs, proof objects, plans, ABI records and installed JIT dumps provide instruction evidence. Candidate cache blobs are retained by name or plausible wrapper-size difference, with ambiguity preserved for actual-byte matching.

The six ARM archives behind57f4600c0 contain logs and code lengths but no native cache blobs or installed JIT instruction dumps. Spark run9 on the same43f image supplies active-program identities; its hot-program selection remains distinct from the TCG startup census. Static P objects are not substituted for installed code after load-time LTO. Missing byte-category observations will be explicit in the final table.

The requested accounting covers frame/prologue/epilogue, inline helpers, copied shared C routines, CO-RE metadata, pools and padding, with an explicit application/otherwise-unattributed code remainder. ELF/debug/CO-RE file sections are distinct from installed executable length. A section's existence in P alone does not mean its bytes enter the installed program. External kernel/module helper bodies are likewise not counted as bytes copied into every program.

`inventory.py` reads the published archives in place, retains selected raw evidence under `inventory/`, and writes `inventory.json`. No program is loaded or executed. The inventory is preparation for attribution, not the requested completed size table.

Inventory2291235 completed with296cache records,30installed dump artifacts and six hot identities per architecture. All selected artifacts match retained byte counts/SHA256. The selected x86 programs are OTel native_tracer_e, BCC sys_enter, Cilium cil_from_contai, Tetragon generic_tracepo, Tracee tracepoint__raw and Katran balancer_ingres. The exact4ac snapshot has original/native dumps for five hot programs; the hot Tetragon tracepoint loaded later than its snapshot, leaving its instruction/cache capture absent. Its measured14942JIT/13643native lengths remain, not zero. Separate518tracepoint captures can supply bounded later-image evidence but must not be relabeled4ac bytes. The full size table remains under analysis.
