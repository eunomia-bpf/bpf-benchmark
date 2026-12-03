# arm64 loop-exit remaining complexity paths

Session aloopexit5, 2026-12-03 UTC. Diagnosis source snapshot:
81250bc5e8d3529f4d34df23c0725d1dc8bbd7fd.
Retained run: aloopexit4 batch001, generation base
34bbd9c13e4ac45d430907e61fc4ac330d80118b plus its loop-layout candidate,
subsequently landed as 79355074fb32b72ca425df2d9aab6fe68a6baef1.
The prior receipt records verify source commit
7af777daa2130dff6b77289e410a0e3e1cdbb473; verify-tool.txt preserves its digests.

| Application scope | Before accepted | After accepted | Newly loaded |
| --- | ---: | ---: | ---: |
| Tetragon named requests | 1/16 | 1/16 retained | 0 |
| Tetragon whole application | unmeasured here | unmeasured here | 0 |

The existing stock-verifier logs were summarized with vlog.py. Every request
is recorded in per-request.tsv with its retained B digest. Fourteen refused
requests have identical B bytes and the same B10693 stop. post-Z9ztjU stops
at B3939. Each reaches 16,777,217 processed instructions against its existing
16,777,216 limit. post-EeZd6b retains its accepted verdict at 3,538,959
processed instructions. This session performs source diagnosis and reads
retained artifacts; it generates no candidate B and performs no new load.

## Fourteen requests sharing post-5sOQk2

BTF/DWARF source locations in retained B map B10677-B10694 to generated
source line 6230: P 0x1de4, ldp w8,w9,[sp,#96]. B10695-B10716 includes
line 6234: P 0x1de8, ldp w10,w11,[sp,#104]. Together B10677-B10716
reconstruct four 32-bit scalar words using 16 byte loads, 12 shifts, and
12 ORs. The arena bytes have independent scalar ranges 0..255 in the tail;
B10693 is an OR instruction, where the analysis budget expires.

P 0x1c70 initializes these 16 bytes with stp xzr,xzr,[sp,#96]. P 0x1c84
stores x27 twice; P 0x1c1c sets x27 to 0x100000001. P also updates the
individual 32-bit flags using comparison results, including P 0x1de0.
P 0x1df4-0x1e00 merges the four restored flags and branches; the enclosing
loop has P 0x1c10 w19=10 and P 0x1c54 decrement/exit.

arm64_sim_local_bpf.h:934-970 reconstructs sub-64-bit stack reads from map
bytes. Its local saved-scalar representation at lines 331-360 and
1015-1030 serves aligned 64-bit stores/reads. A 32-bit store follows the
byte-write path and clears the whole-word saved tag; the 32-bit flag reads
do not recover a local scalar representative. This identifies a concrete
place where B loses scalar information that P stores locally. A future
candidate can preserve the scalar values/ranges of these narrower accesses,
with correct overlapping writes and alias invalidation. The fraction of
state growth attributable to this representation has not been measured.
The retained tail reports max_states_per_insn=30, total_states=644619,
peak_states=1772, and stack depth 384.

## post-Z9ztjU

B source line 1333 maps to P 0x618, ldrb w8,[x2,w10,uxtw]; line 1337 maps
to P 0x61c, strb w8,[x0,w10,uxtw]. B3877-B3938 expands the byte read's
provenance/fault cases before the store. The refusing tail has source tag
R7=0, source R5 a negative scalar, and byte index R6=4. B3895 follows the
address-below-4096 fault case, leaves R1=0, and B3938 writes that zero to a
buffer_heap_map pointer. B3939 reloads a simulator value when the budget
expires. The B3939 instruction itself is not a memory-safety refusal.

P 0x5e8 increments w23, P 0x5ec compares it with 2048, and P 0x5f0 returns
to P 0x354. Its 4/2/1-byte remainder paths precede this outer backedge.
The retained state has the outer count at 2046 (fp-376). The tail reports
max_states_per_insn=82, total_states=618232, peak_states=19793, stack depth
400. The next investigation for this request is the native loop's repeated
source-provenance/fault and copy-remainder expansion, separate from the
fourteen-request stack-flag representation. These observations establish
the exhausted path; they do not establish a P-side safety defect.

## Artifacts and continuation

Committed files include per-request verdicts, one-line verifier summaries,
short register tails, retained B disassembly slices, regenerated source
slices, and the P instruction range. Source slices were rendered from the
retained proof objects with the unchanged micro-generator at the diagnosis
snapshot; no compilation or load occurred. Full raw inputs and scripts:
/workspaces/kprog-raw/aloopexit/session5/.

Next: start a new task worktree at current master. Begin with the four
32-bit stack flags at P 0x1de4/0x1de8 and ARM64_SIM_L_STACK_READ_OWNED_INTO,
ARM64_SIM_L_STACK_WRITE_OWNED in kprog/arm64/arm64_sim_local_bpf.h. Use the
retained input groups and representative request metadata from aloopexit4.
Generate fresh B for the named problem and load each affected request once;
preserve post-EeZd6b acceptance. The coordinator's census supplies whole-app
counts. A semantics-preserving candidate and its fresh per-program loads
remain outstanding. No production change was made in this session.
