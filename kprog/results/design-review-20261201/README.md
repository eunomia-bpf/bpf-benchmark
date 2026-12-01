# Design conformance review of production commits since 2026-11-29T00:00Z

Authority: kprog/docs/design.md, then the operator's words in kprog/docs/user-instruction.md
("没有额外的 受信改写, 只有 LTO" 2026-11-14; "不允许放进编译过程, 不是用头文件兼容吗" 2026-11-15;
"禁止加任何额外的 check" 2026-11-16; "我们是不是要确保完全符合设计, 也不做多余的事情" 2026-12-01).
Design sentences used:

- D1 (Compilation pipeline): "验证之后对代码的全部变换就是 LTO" — the linker binds map addresses, helpers and relocations, inlines map lookups and helpers, folds frozen .rodata; semantics preserved.
- D2 (Safety argument): "`I` 绝不做掩码、边界插入或 sandbox 调整 … 不插任何检查的纯忠实翻译".
- D3 (Boundary Rules): pointer uses must be "表示成 verifier 能检查的形式 … 而不是把它当成不透明 scalar 绕过去 … 无法忠实表示的程序形态必须被拒绝".
- D4 (State Model): the verification side may encode native state as stack slots / shadow state for the verifier, provided it corresponds one-to-one with the run side.

Scope: 77 commits touching vendor/bpf, kprog/x86, kprog/arm64, kprog/libnativeloader, kprog/trusted_*.py
(results, docs and formal skipped). Read from the diffs and commit messages; nothing was built or run.
Verdicts: **F** follows the design, **B** goes beyond the design, **?** unclear (needs the coordinator's decision).

## Summary: items the coordinator should look at first

| Rank | Commit(s) | Why |
|---|---|---|
| 1 | f14c634b97, 7f9748d4a8, 37c0b2625a | B IR pass turns pointer-derived values (arena indices, arena-base differences) into scalars through a volatile private word. This removes provenance the verifier would otherwise check. |
| 2 | ae00f2eaa9 | native_link rewrites executed P (LDADDAL → STADD, acquire/release dropped) after B was checked on the original bytes. |
| 3 | aa078ade1d, 9cd68c247e | Kernel-mode native blobs differ from proof-mode blobs (entry register save/restore pairs removed, return-transfer word dropped). Executed bytes ≠ checked bytes. |
| 4 | 6ecb944f6c | B replaces P's raw read of `jiffies_64` by a `bpf_jiffies64` call, so a read the stock verifier rejects ("invalid mem access 'scalar'") is accepted in B while P keeps the raw load. |
| 5 | af28a8bb86, 13bc62a629 | P is loaded and run when B fails stock verification; the verdict is only logged (`b_stock_passed:false`). This is the operator's direct-native measurement path, but it is not the design's "accept, then run". |
| 6 | 73d5d44fe3, ffadba4ea7, 7b05eea2f7, 167f1ee044, 79c553fc4d, d4a0e258c8 | B pass rewrites/duplicates P's own compares so the verifier sees bounds on the register that is used. Arithmetic equivalence is argued in comments; no executed code changes. |

## Per-commit table (oldest first)

### A. Native link and loader (P / load path)

| Commit | Changes | Design / quote | Verdict |
|---|---|---|---|
| ce804e2e2f | timing/diagnostic records in loader and frozen_ir.rs | none needed (no P/B change) | F |
| d573e0f07a 976e15e948 806407a6fa efda1c1078 1afe37cb94 dde5479a0c 776dde3cac 197b0015bf ed2ce541dd | ARM and x86 link: a map lookup in a local function or after a control-flow join binds to its own map (full map name wins over truncated callsite names; agreed identities propagate across joins; tests) | D1 "绑定并内联 map 查找和 helper (对应 do_misc_fixups)" | F |
| e37d79a6a8 b50f3fa864 28eea096d7 350a52e232 0b73fa47fb c65431c7d7 3056decf29 | tail-bound folding, branch relaxation, symbol retention, LPM body sharing, loader symbol cache | would have been P rewrites (tail fold, branch relaxation) | reverted at 2026-11-30T00:07Z by 11be0aca9d fb0ee3be3d f1dbe4fb0f db1a1ddf17 1b8f5a8e3d 6e92420a51 82929ae15c; net zero |
| a7cecb664b | map update/delete targets taken from the program's own helper targets, no per-map debugfs query | D1 (bind helpers) | F |
| 4aafafeea9 | map immutability from the source fd's freeze flag | D1 (fold frozen .rodata) | F |
| b16fe6df07 | B proof globals bound through source map metadata after P folding | B is expressed over the same maps | F |
| 4d97c6bfec then 8537342245 | ARM helper call: relocation slot, then back to `mov`+`blr` with empty relocation table | D1 (bind helpers); net result is the earlier form | F |
| f94376e8ed (Makefile) | arm64 native compile targets LSE | compile flag at P production ("生成时优化") | F |
| f4477d133f (native_compat.h) | arm64: `update_min` predefined with the BPF asm meaning (unsigned compare) | header-compat route (2026-11-15); makes native P compute what the source BPF computes | F (header override of an upstream macro; operator-accepted route) |
| **ae00f2eaa9** | native_link: dead-result LSE atomics (LDADD/LDCLR/LDSET, any A/R suffix) emitted as ST<op> | cites kernel JIT's `emit_lse_atomic`; operator 2026-12-01 asked "带原子加 LD→ST 的改写??? 为啥要这样?" | **B**: instruction rewrite with a liveness scan, ordering bits dropped, after verification; B was generated from the original bytes. D1 allows binding/inlining, not a peephole |
| **aa078ade1d** | native_link kernel mode only: removes duplicate x23–x28 save/restore pairs in entry prologues/epilogues | none | **B**: executed entry differs from the proof-mode entry |
| **9cd68c247e** | kernel blob omits the `mov x7,x0` return word that proof blobs keep | none | **?** (return transfer; kernel and proof blobs now differ) |
| 296aa08566 (native_loader_trusted.cpp part) | loader side of moving B's stack bytes to a private map | see C | ? |

### B. Trusted service, specializer, packaging (load path)

| Commit | Changes | Verdict |
|---|---|---|
| **af28a8bb86** | `load_service_artifacts` executes the submitted P ("load-direct"); the recompiled simulator path is removed | **?** P is not rewritten; B only supplies the verdict. Matches the operator's direct-native words, but see 13bc62a629 |
| **13bc62a629** 69150cf7a7 5f9acbefee | loader runs B generation and stock verify, then loads P whether or not B passed; verdict and error go to the shim log | **?** matches "Direct native path … 要保留"; design says run after accept |
| 2edf257090 81950fb390 8c078a9a5d 5039acee6c 0942897f30 f5b8771255 af62a3d1b4 da3a0a1abc 15f567e625 f270bec35d | packaging of service and tools, shared B normalization, B artifact cache keyed by content; stock verification stays live per load | F (infrastructure; no P/B semantics; cache hit returns the same generated B) |
| 5e6c72a522 284813eb21 d5aa76fb51 | see C (ARM) | see C |

### C. B generator and simulators (what the verifier sees; B is never executed)

| Commit | Changes | Design | Verdict |
|---|---|---|---|
| d4a0e258c8 ffadba4ea7 420d176e96 9282a832ff 7b05eea2f7 7d86596e43 a3601435bf e7443c360b 167f1ee044 79c553fc4d 5e6c72a522 284813eb21 | `packet_bounds_ir.cpp` (x86 and arm64 shared) and `generate_micro_sim_proofs.py` recognize P's own SKB headlen guards and carry them into packet-pointer ranges (computed `data_end`, wide masked registers, register thresholds, threshold-first compares, ARM entry aliases, bytewise CB reads, readonly map lookup and private stack accesses do not invalidate ranges). 167f1ee044 enters a threshold above 64 KiB as `threshold & 0xffff`; the original predicate stays | D4 (verification side encodes native state for the verifier). Mechanism exists since 2026-11-14 (487f41adf8). Adds a derived `packet_bound` compare in B that P does not execute. D2 forbids *inserting* checks | **?** expression of P's own guard (F in intent); each recognizer is a template match, so a wrong match would hand the verifier a bound P does not have |
| **73d5d44fe3** | rewrites `(x & 0xff00) <= K` into the low-bit window compare so the verifier bounds `x` | predicate argued equal for contiguous masks | **?** rewrites what B computes (equivalent form), needed only to make the verifier accept |
| **6ecb944f6c** | B reads `jiffies_64` through `bpf_jiffies64` | D3 (reject forms that cannot be represented faithfully) | **B** |
| **7f9748d4a8 f14c634b97 37c0b2625a** | arena indices and arena-base differences go through `kprog_launder_word` (volatile store and reload), so the verifier sees scalars; f14c634b97 extends the trigger from "index has pointer bits" to "address escapes into a PHI/select/call/store" | D3 "不是把它当成不透明 scalar 绕过去" | **B**: provenance hidden from the verifier by construction; the argument "the arena arm only runs for stack-relative integers" is not checked by the verifier |
| 296aa08566 | x86 B: simulated stack bytes in a private `.bss.kprog_stack` map value; pointer representatives in local cells; STACK-tag conditions on representative save/restore dropped | D4 | ? (stack bounds now checked as map-value bounds; representatives carry pointer types) |
| bfbe5b3373 cd0271f278 | x86 call and ARM saved LR keep a CODE-tagged local representative; return dispatches on it, erased on any overwrite | D4 | ? (return dispatch reads the representative, not the bytes) |
| dd63a74714 88b2cd4253 | B reads a context field with the displacement in the load (volatile typed load) | expression to verifier | F |
| 5fe600ebc0 5221f0ef01 e74c870632 0f7d982d46 | smaller B frames: one volatile slot per cell, four-bit tags in shared words, no ghost cell when a store source is provably scalar (fixed-point tag analysis in the generator), erase by cell range (widths above 2^40 clamp), arm64 only pointer-capable words | D4 | F (soundness of the analyses is the risk; conservative on unsure) |
| 1f2d9b3d8a | arm64 probe-load helper function made global with a scalar base so it is verified once | expression to verifier; loads are the same `bpf_probe_read_kernel` calls | F |
| 8ef825517f | arm64 simulator: `arm64_sim_direct.h` single source, generator deleted (byte-identical .bpf.o) | none needed | F |
| c4c0275fa3 | regenerated vmlinux headers for the rebuilt kernel | compile input | F |

## Notes for the decision

- Items marked **B** in A and C are the candidates for removal: ae00f2eaa9, aa078ade1d, the three launder commits (7f9748d4a8, f14c634b97, 37c0b2625a), 6ecb944f6c.
- Removing the launder commits probably brings back "pointer += pointer" and "scalar minus map pointer" rejections on Cilium and Tetragon B; those rejections are the verifier's verdict on B as generated, and under D3 they are results, not defects to repair.
- The packet-bounds family and the tag/representative family (C rows marked ?) share one risk: a template or analysis error gives the verifier facts that P does not have. They are expressions of P's own guards and state, not rewrites of P.
- Nothing in the 77 commits changes x86 P after verification except through native_link (ae00f2eaa9 is arm64 only; aa078ade1d and 9cd68c247e are arm64 only).
