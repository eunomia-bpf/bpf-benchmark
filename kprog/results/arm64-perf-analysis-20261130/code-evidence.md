# Selected code evidence

All ARM instruction excerpts below are retained pre-load P, not installed code. Full disassembly locators and hashes: static-P-metrics.tsv.
trace_sys_exit run9/run11 symbol bytes are equal, 6144B, SHA256 652dd03449e5c291ce3097d094e942ce75db444a199c029aed2994306ecf91ce.

## BCC count atomic at object0x1e0

```text
     1d0:      	nop
     1d4:      	nop
     1d8:      	nop
     1dc:      	nop
     1e0:      	ldaxr	x8, [x19]
     1e4:      	add	x8, x8, #0x1
     1e8:      	stlxr	w9, x8, [x19]
     1ec:      	cbnz	w9, 0x1e0 <sys_exit+0x140>
     1f0:      	ldrb	w8, [x22]
```

## BCC tiny open entry

```text
00000000000001c0 <fentry_vfs_open>:
     1c0:      	adrp	x8, 0x0 <kprobe_vfs_read>
		00000000000001c0:  R_AARCH64_ADR_GOT_PAGE	stats
     1c4:      	ldr	x8, [x8]
		00000000000001c4:  R_AARCH64_LD64_GOT_LO12_NC	stats
     1c8:      	add	x8, x8, #0x18
     1cc:      	ldxr	x9, [x8]
     1d0:      	add	x9, x9, #0x1
     1d4:      	stxr	w10, x9, [x8]
     1d8:      	cbnz	w10, 0x1cc <fentry_vfs_open+0xc>
     1dc:      	mov	w0, wzr
     1e0:      	ret
		...
```

## Tracee agreeing join and lookup

```text
    8500:      	ldr	x24, [x20, #0x7f10]
    8504:      	str	x8, [sp]
    8508:      	ldr	x0, [x0]
		0000000000008508:  R_AARCH64_LD64_GOT_LO12_NC	pid_filter_version
    850c:      	bl	0x850c <trace_sys_exit+0x39c>
		000000000000850c:  R_AARCH64_CALL26	bpf_map_lookup_elem
    8510:      	ldr	w8, [x20, #0x24]
    8514:      	mov	x25, x0
    8518:      	str	x8, [sp, #0x38]
    851c:      	cbz	x0, 0x854c <trace_sys_exit+0x3dc>
    8520:      	add	x1, sp, #0x38
    8524:      	mov	x0, x25
    8528:      	bl	0x8528 <trace_sys_exit+0x3b8>
		0000000000008528:  R_AARCH64_CALL26	bpf_map_lookup_elem
    852c:      	cbz	x0, 0x854c <trace_sys_exit+0x3dc>
    8530:      	ldp	x21, x8, [x0]
    8534:      	mvn	x8, x8
    8538:      	ldr	x9, [sp, #0x38]
    853c:      	sub	x28, x28, #0x1
    8540:      	cmp	x28, x9
    8544:      	b.hs	0x8564 <trace_sys_exit+0x3f4>
    8548:      	b	0x8580 <trace_sys_exit+0x410>
    854c:      	mov	x21, xzr
    8550:      	mov	x8, #-0x1               // =-1
    8554:      	ldr	x9, [sp, #0x38]
    8558:      	sub	x28, x28, #0x1
    855c:      	cmp	x28, x9
    8560:      	b.lo	0x8580 <trace_sys_exit+0x410>
    8564:      	cmn	x24, #0x1
    8568:      	b.eq	0x8574 <trace_sys_exit+0x404>
    856c:      	cmp	x9, x24
    8570:      	b.ls	0x8580 <trace_sys_exit+0x410>
    8574:      	ldr	x9, [sp]
    8578:      	and	x8, x8, x9
    857c:      	orr	x21, x8, x21
    8580:      	ldr	w8, [x20, #0x28]
    8584:      	str	x8, [sp, #0x38]
    8588:      	cbz	x25, 0x85d8 <trace_sys_exit+0x468>
    858c:      	add	x1, sp, #0x38
    8590:      	mov	x0, x25
    8594:      	bl	0x8594 <trace_sys_exit+0x424>
		0000000000008594:  R_AARCH64_CALL26	bpf_map_lookup_elem
    8598:      	cbz	x0, 0x85d8 <trace_sys_exit+0x468>
    859c:      	ldp	x8, x9, [x0]
```

## Reference source efda1c107:kprog/x86/native_lab/native_link/src/main.rs:2185

```text
2185:         // The map a register holds is known only along straight-line code: at a branch
2186:         // target another path may bring another map (a jump table may land anywhere).
2187:         let (join_words, any_join) = arm64_branch_targets(&bytes);
2188:         let mut reg_map_names: [Option<String>; 32] = std::array::from_fn(|_| None);
2189:         for (local_word_index, word) in bytes.chunks_exact(4).enumerate() {
2190:             if any_join || join_words.contains(&local_word_index) {
2191:                 reg_map_names = std::array::from_fn(|_| None);
2192:             }
```

## Reference source efda1c107:vendor/bpf/Makefile:56

```text
56: NATIVE_TARGET_FLAGS := $(if $(filter arm64 aarch64,$(ARCH)),--target=aarch64-linux-gnu)
57: # Use branches for selects after source loops have been unrolled, too.
58: NATIVE_ARCH_CFLAGS := $(if $(filter x86,$(ARCH)),-march=native -mno-red-zone -mgeneral-regs-only -mllvm -x86-cmov-converter-force-all) \
59: 	$(if $(filter arm64 aarch64,$(ARCH)),-mtune=neoverse-n1 -mgeneral-regs-only -mno-outline-atomics -ffixed-x26)
60: NATIVE_CFLAGS := $(NATIVE_TARGET_FLAGS) -O3 -g -fPIC -c -DMICRO_NATIVE \
61: 	-fomit-frame-pointer $(NATIVE_ARCH_CFLAGS) -fno-stack-protector \
62: 	-fno-asynchronous-unwind-tables -fno-unwind-tables -fno-jump-tables \
63: 	-fno-optimize-sibling-calls \
64: 	-Xclang -fembed-bitcode=all \
65: 	-Wno-unknown-attributes -mllvm -switch-to-lookup=false
66: KATRAN_NATIVE_CFLAGS := $(NATIVE_TARGET_FLAGS) -O3 -g -fPIC -c -DMICRO_NATIVE \
67: 	-fomit-frame-pointer $(NATIVE_ARCH_CFLAGS) -fno-stack-protector \
68: 	-fno-asynchronous-unwind-tables -fno-unwind-tables -fno-jump-tables \
69: 	-fno-optimize-sibling-calls \
```

## Historical Tetragon field access

```text
bpf_generic_kprobe_v61.native.o:generic_kprobe_process_filter, text0x89c0
runs5/6-7/8: add x9,x21,#0x60       # synthetic flavor offset96
runs9/11:   add x9,x21,#0x938      # target thread_pid offset2360
text0x89d0: ldr x8,[x9]
```

bpf_task.h49-59 casts real task_struct to task_struct___local and reads its thread_pid through the CO-RE expression. vmlinux.h28-33 defines the flavor. The42-row table records each actual instruction and object SHA. The independent canonical BTF table identifies thread_pid2360 and cgroups3280. DWARF's full task_struct type alone is insufficient: the synthetic flavored type is the faulty expression's type.
