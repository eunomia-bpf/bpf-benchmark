# Tracee pointer-difference group

The 15 x86 baseline pointer-difference refusals have scalar raw-read refusals
in the retained vfsmall17/rotate run. The accepted count for these requests is
0/15 in each run. The two runs retain their own verdicts and B identities.

Thirteen addresses originate in `bpf_get_current_task`. Its stock kernel
prototype in `vendor/linux-framework/kernel/trace/bpf_trace.c:760` returns
`RET_INTEGER`. Twelve native programs add 44 to that result and read a 32-bit
field. `process_execute_failed_tail` adds 3416 and reads an eight-byte field.
The retained B calls helper 35, receives a scalar and attempts the corresponding
raw load. `pointer-traces.tsv` identifies every native PC and B instruction.

The other two programs, `trace_ret_vfs_read_tail` and
`trace_ret_vfs_readv_tail`, read the first eight bytes of an `args_map` value
at native PC 0x47, spill the bits to their native stacks and reload them into
RBX. Native PCs 0x2c9a and 0x2c65 load through RBX. The BTF source records
identify the corresponding MOV_LOAD handler and raw-load implementation.
`capture_file_read` in the frozen Tracee source obtains this file address from
`saved_args.args[0]`. Ordinary map value bytes supply scalar bits.

These are P-side raw accesses to scalar addresses. Their native programs retain
the frozen instructions. The earlier B-side pointer-subtraction path is covered
by 0364ec053b; this audit retains the later raw-read refusals. The compiler and
checker are unchanged in this audit. No B is loaded again.

`trace-pointers.py` reads the two retained verdict sets, compressed checker logs,
BTF line records and native disassemblies. `pointer-traces.json` contains the
native, linked-proof and B object hashes, source/tool commits and local source
contexts. `pointer-evidence.tar` retains the fifteen pairs of checker logs and
compressed native disassemblies.
