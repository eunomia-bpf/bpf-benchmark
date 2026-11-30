# Per-CPU source evidence

Read recorded source only; no link/emission/verifier/guest execution.

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:1506

```text
1504:     const X10: u32 = 10;
1505:     const A64_MOV_X0_XZR: u32 = 0xaa1f_03e0;
1506:     const A64_MRS_X10_TPIDR_EL1: u32 = 0xd538_d08a;
1507:
1508:     if spec.max_entries == 0 {
1509:         bail!("arm64 array lookup max_entries must be non-zero");
1510:     }
```

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:1558

```text
1556:     const X8: u32 = 8;
1557:     const X10: u32 = 10;
1558:     const A64_MRS_X10_TPIDR_EL1: u32 = 0xd538_d08a;
1559:
1560:     if matches!(
1561:         spec.kind,
1562:         LookupKind::Call
```

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:1539

```text
1537:     }
1538:     if matches!(spec.kind, LookupKind::PerCpuArray) {
1539:         words.push(A64_MRS_X10_TPIDR_EL1);
1540:         words.push(a64_add_shift64(X0, X0, X10, 0)?);
1541:     }
1542:
1543:     let done_branch = words.len();
```

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:1595

```text
1593:             words.push(a64_add_imm64(X0, X0, spec.key_offset)?);
1594:             words.push(a64_ldr_u64(X0, X0, 0)?);
1595:             words.push(A64_MRS_X10_TPIDR_EL1);
1596:             words.push(a64_add_shift64(X0, X0, X10, 0)?);
1597:         }
1598:         LookupKind::Call
1599:         | LookupKind::LpmTrie
```

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:2804

```text
2802:     Ok(RewriteResult {
2803:         blob,
2804:         relocs: Vec::new(),
2805:         map_patches,
2806:         callee_saved_mask,
2807:         proof_relocs,
2808:         proof_data_relocs: Vec::new(),
```

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:2808

```text
2806:         callee_saved_mask,
2807:         proof_relocs,
2808:         proof_data_relocs: Vec::new(),
2809:         proof_symbols,
2810:         load_sites,
2811:     })
2812: }
```

## efda1c107:kprog/libnativeloader/src/native_loader.cpp:2583

```text
2581:         return true;
2582:     }
2583:     if (t == BPF_MAP_TYPE_PERCPU_ARRAY) {
2584: #if defined(__x86_64__)
2585:         if (this_cpu_off_addr == 0) {
2586:             fail("this_cpu_off not in /proc/kallsyms");
2587:         }
```

## efda1c107:kprog/libnativeloader/src/native_loader.cpp:2612

```text
2610:         return true;
2611:     }
2612:     if (t == BPF_MAP_TYPE_PERCPU_HASH) {
2613:         uint32_t rounded = (shape.key_size + 7) & ~7u;
2614:         site.target_addr = htab_lookup_elem_kernel_addr(shape.key_size);
2615:         site.kind = CompanionLoad::LookupSite::Kind::PerCpuHash;
2616:         site.key_offset = htab_offsets.key + rounded;
```

## efda1c107:kprog/libnativeloader/src/native_loader.cpp:2625

```text
2623:         return true;
2624:     }
2625:     if (t == BPF_MAP_TYPE_LRU_PERCPU_HASH) {
2626:         site.kind = CompanionLoad::LookupSite::Kind::Call;
2627:         site.target_addr = htab_lru_percpu_map_lookup_elem_kernel_addr();
2628:         return true;
2629:     }
```

## efda1c107:kprog/x86/micro-prog/inline_array.py:82

```text
80:         # translation in its existing kernel helper, including NMI context.
81:         preamble += '''
82: extern void *bpf_this_cpu_ptr(const void *);
83: typedef unsigned __kprog_percpu_u32 __attribute__((aligned(1),may_alias));
84: static __attribute__((always_inline)) inline void *
85: __kprog_percpu_array_lookup(void *map,const void *key) {
86:     unsigned index=*(const __kprog_percpu_u32 *)key;
```

## efda1c107:kprog/x86/micro-prog/inline_array.py:91

```text
89:     const void *base=*(void *const *)((const char *)map+%(pptrs)d+
90:         (unsigned long)(index&mask)*sizeof(void *));
91:     return bpf_this_cpu_ptr(base);
92: }
93: ''' % fields
94:         aliases = []
95:         for index, name in enumerate(percpu_arrays):
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:505

```text
503:
504: 	emit_a64_mov_i64(dst_reg, (__force const u64)ptr, ctx);
505: 	if (cpus_have_cap(ARM64_HAS_VIRT_HOST_EXTN))
506: 		emit(A64_MRS_TPIDR_EL2(tmp), ctx);
507: 	else
508: 		emit(A64_MRS_TPIDR_EL1(tmp), ctx);
509: 	emit(A64_ADD(1, dst_reg, dst_reg, tmp), ctx);
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:1260

```text
1258: 			if (dst != src)
1259: 				emit(A64_MOV(1, dst, src), ctx);
1260: 			if (cpus_have_cap(ARM64_HAS_VIRT_HOST_EXTN))
1261: 				emit(A64_MRS_TPIDR_EL2(tmp), ctx);
1262: 			else
1263: 				emit(A64_MRS_TPIDR_EL1(tmp), ctx);
1264: 			emit(A64_ADD(1, dst, dst, tmp), ctx);
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:2067

```text
2065: 			put_unaligned_le64(value, rw + r->offset);
2066: 			continue;
2067: 		case BPF_NATIVE_RELOC_ARM64_PERCPU:
2068: 			if ((u64)r->offset + sizeof(word) > native->len)
2069: 				return -ERANGE;
2070: 			word = cpus_have_cap(ARM64_HAS_VIRT_HOST_EXTN) ?
2071: 				0xd53cd04aU : 0xd538d08aU;
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/include/asm/percpu.h:18

```text
16: {
17: 	asm volatile(ALTERNATIVE("msr tpidr_el1, %0",
18: 				 "msr tpidr_el2, %0",
19: 				 ARM64_HAS_VIRT_HOST_EXTN)
20: 			:: "r" (off) : "memory");
21: }
22:
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/include/asm/percpu.h:29

```text
27: 	 * the register access against barrier() as in __kern_my_cpu_offset.
28: 	 */
29: 	return read_sysreg(tpidr_el2);
30: }
31:
32: static inline unsigned long __kern_my_cpu_offset(void)
33: {
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/include/asm/percpu.h:41

```text
39: 	 */
40: 	asm(ALTERNATIVE("mrs %0, tpidr_el1",
41: 			"mrs %0, tpidr_el2",
42: 			ARM64_HAS_VIRT_HOST_EXTN)
43: 		: "=r" (off) :
44: 		"Q" (*(const unsigned long *)current_stack_pointer));
45:
```
