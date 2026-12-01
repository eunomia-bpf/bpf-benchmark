# Group 1 (modified ctx pointer) and group 5 (`call unknown#-1`), 2026-12-01

## Setup
Image `sha256:5c294ebf54afee1c2c2dd6fb2439bfcc601ed7dfa69cb9580f40fb60b4e8c43b`, built from master e7443c360b (contains dd63a74714 and 88b2cd4253) with the same recipe as 8e01cab36c4c; all 112 native P objects equal the d295 manifest, all 119 staged P files unchanged. Check on CPUs 8-11 (guest 4 vCPU, 16 GB), frozen entry, one 10 s sample, stats on, apps `bcc/set` then `tetragon/observer`; BCC finished rc=0, Tetragon is still running. Intermediates (*.mir, *.bc, *.tmp, *.i) were removed by the same loop as before (`intermediates.json` in the rerun directory).

## Group 1 on BCC (14 programs before): 10 pass, 4 refused
BCC total now 18 of 25 pass (was 8 of 25). The 14 programs that failed with "modified ctx ptr" before, now:
- pass (10): `tracepoint__sys` x4, `kprobe__cap_cap` x2, `tcp_v4_connect`, `tcp_v6_connect`, `blk_account_io_*`, `sys_exit`.
- `inet_sock_set_state` (id 123): still `dereference of modified ctx ptr R2 off=30 disallowed`. B insns `32: r2 = r1`, `33: r2 += 30`, `34: if r2 s> 0xffffffff goto`, `35: r2 = *(u16 *)(r2 +0)`. Native: `0x9d: lea rax,[rdi+0x1e]; test rax,rax; jns` then a load through rax, i.e. P itself advances the ctx pointer and applies the inline kernel-read address check. Site: the DISP_LEA result carries no displacement for the following MOV_LOAD, so the load has offset 0 (`x86_sim_local_bpf.h` MOV_LOAD default arm, `X86_SIM_L_FIXED_LOAD_RAW`, and the LEA handler). Same family as group 2 (P reads a kernel pointer with a guarded plain load where the tracepoint source used a probe read).
- `tcp_v4_connect_ret` (144) and `tcp_v6_connect_ret` (195): ctx now accepted, next error is group 2: `276: (61) r3 = *(u32 *)(r1 +0)` / `R1 invalid mem access 'scalar'` (guard `270: if r1 s> 0xffffffff`), v6 at `102: r6 = *(u16 *)(r1 +0)`.
- `sched_switch` (182): now `499: (85) call unknown#-1`, group 5 (below).
The other BCC refusals are unchanged: `block_rq_insert/issue/complete` group 2 (`54/94/92: ... *(u64 *)(r3 +0)` scalar).

## Group 1 on Tetragon (7 before)
Tetragon in progress (order of the entry): the first five verdicts are in.
- `event_exit_disable` (id 337 in this run): `84: (61) r2 = *(u32 *)(r3 +0)` / `R3 invalid mem access 'scalar'`, group 2.
- `event_wake_up_n..` (339): `28: (61) r7 = *(u32 *)(r2 +0)` / `R2 ... 'scalar'`, group 2.
- `event_exit_acct` (333), `execve_rate` (341), `execve_send` (343): unchanged groups 2, 3, 4.
`tg_kp_bprm_comm` and the four `generic_kprobe` ctx programs are behind `event_execve` (largest request, generating); see the last section for their state.

## Group 5, `call unknown#-1`
Marker: the extern `__x86_sim_unresolved_indirect_target()` (`kprog/x86/micro-prog/generate_micro_sim_proofs.py:1511-1550, 2039-2042`), emitted as the `default:` arm of every generated return dispatch `x86_sim_ret_dispatch_<addr>`. It is not the unsupported-helper arm (`X86_SIM_L_UNSUPPORTED_HELPER`, which none of these programs reaches); `refusal-classes.md` group 5 is corrected accordingly.
Native shape: a local subroutine reached by `call` from 3 sites and left by one `ret`. Tetragon `generic_kprobe_actions` x4 (first run, B insn 3469): calls at 0xbf, 0xe0, 0x101 to the subroutine at 0x130, return addresses 0xc4, 0xe5, 0x106, `ret` at 0xe6e, dispatch `x86_sim_ret_dispatch_e6e` with exactly those three cases then the marker; `generic_retkprobe_actions` (B insn 3040): same call sites, `ret` at 0xb9f, dispatch `x86_sim_ret_dispatch_b9f`. BCC `sched_switch` (B insn 499): one call at 0xc to the subroutine at 0x19, return address 0x11, `ret` at 0x424, dispatch `x86_sim_ret_dispatch_424` with the single case 0x11.
Why the arm stays reachable: `X86_SIM_X86_SUB_RET` (`x86_sim_local_bpf.h:4523`, inline twin `x86_sim_inline.h:624`) sets `__x86_sim_ret_addr = X86_SIM_L_STACK_READ(rsp, 64)`, a read of the byte arena in the `.bss.kprog_stack` map value, and `X86_SIM_X86_CALL` wrote the address there with `X86_SIM_L_STACK_WRITE`. The verifier gives every read of map memory an unknown scalar, so each case compare is open and the default arm is reachable; the marker call is then rejected. The B instruction at the marker is the `call -1` listed above, one per program, preceded by the compare chain on the reloaded return address (for e6e: `1389: if r2 == 0xc4`, `1390: if r2 == 0xe5`, `1391: if r2 == 0x106`, `1392: goto <marker>`). B-side; the return address is a known set of code addresses that B stores itself.

## Group 1 on Tetragon, final (35 verdicts of the regenerated run on image 5c294ebf54af, rows by emission order)
Of the 7 programs that stopped at "modified ctx ptr" before: 0 stop there now. The regenerated run has 0 modified-ctx errors in 35 verdicts and 4 passes (the earlier image had 0 of 37). Pairing the 7 by emission order: 1 passes (`generic_kprobe`), 5 move to group 2 (`event_exit_disable`: `80: (61) r2 = *(u32 *)(r3 +0)`; `event_wake_up`: `28: (61) r7 = *(u32 *)(r2 +0)`; `tg_kp_bprm_comm`: `56: (79) r1 = *(u64 *)(r1 +0)`; two `generic_kprobe`: `595: r1 = *(u64 *)(r8 +0)` and `213: r2 = *(u64 *)(r4 +0)`, all `invalid mem access 'scalar'`), 1 moves to group 4 (`invalid write to stack R10 off=-792`). Group 2 and 4 sites are those in `refusal-classes.md`. The regenerated run is a separate verification run and is not part of the tables in this directory (excluded in `collect.py`).
Group 1 total after the generator change: BCC 10 pass, 1 still ctx (`inet_sock_set_state`, LEA-then-load), 3 reach group 2/5; Tetragon 0 ctx remain.
