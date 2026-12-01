# arm64 native-link: dead-result LSE atomics become the JIT's relaxed store form

Finding 1 of below1-run11-bcc-cilium-katran.md. clang 18 does not emit the zero-register form for a discarded result: the staged P carry
`ldaddal x8, x8, [x19]`, `ldadd x9, x8, [x8]`, `ldsetal ...` with a dead result register (all 15 BCC, 94 Cilium and 370 Tetragon
atomics in the 112 objects have Rt != XZR; Katran, Tracee and OTel have none). The kernel JIT emits relaxed STADD/STCLR/STSET for BPF's non-fetch atomics
(arch/arm64/net/bpf_jit_comp.c emit_lse_atomic; its fetch forms are LDADDAL/LDCLRAL/LDSETAL/LDEORAL).

Change (native_link rewrite_arm64_pass, both link modes): an LDADD/LDCLR/LDSET word (32 or 64 bit, any A/R suffix, including Rt = XZR) whose result register is dead on every
path (forward scan in the function, 48-step budget: overwritten by movz/movn/add-sub immediate/mov/ldr-uimm, or abandoned at bl/ret for x8-x17; any unknown instruction counts as a read)
is emitted as ST<op> Xs,[Xn] (A and R bits cleared, Rt = 31). LDEOR stays (the arm64 simulator has no LDEOR). Fetching forms whose result is read keep their ordering.
Unit tests: 3 new (positive for all suffixes/widths/ops and the XZR form; negative for used result, callee-saved result, LDEOR, byte/half-word, non-atomic words; both conditional paths and loops).
cargo test --release: 27 passed, five runs in a row.

Differential link (lse_store_compare.py): all 721 global functions of the 112 staged natives linked in proof mode with the root's native-link (fd73c3c4...) and the new one.
Words that differ: only the expected LD<op> -> ST<op> transformation, 0 other differences, section lengths and relocations equal.
Rewritten sites summed over the entries' reachable closures (shared callees count once per entry): BCC 14 (of 15 atomics), Cilium 28 (of 94), Tetragon 223 (of 370);
Katran, Tracee, OTel 0 (no atomics). By operation: 220 add, 44 set, 1 clr. Not run on a device; STADD is the zero-register alias family the simulator already covers.

## Removed (2026-12-01)

The rewrite described above is removed from native_link (rewrite_arm64_pass, a64_lse_rmw, a64_reg_dead_from, a64_reg_dead_after,
a64_relaxed_store_form and their three unit tests; cargo test --release: 24 passed). native P keeps clang's LD<op> words, so the
atomics keep clang's ordering. Reason: the design (kprog/docs/design.md, compilation pipeline) makes link-time optimization the
only transformation of the code after verification, and LTO keeps semantics; turning a LDADDAL into a relaxed STADD is an extra
rewrite of P that changes memory ordering. Operator, 2026-12-01 17:2xZ: "带原子加 LD→ST 的改写??? 为啥要这样?" and
"我们是不是要确保完全符合设计, 也不做多余的事情". The freeze-open row for this change is closed. The findings and the differential-link
numbers above stay as the record of what the rewrite did; the root built after the removal is root-20261201g.md.
