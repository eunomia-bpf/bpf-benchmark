# Small-entry frame and return evidence

Recorded source and retained input only; no linking, compilation, verifier or guest execution.

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:2164

```text
2162:     let mut proof_relocs: Vec<ProofReloc> = Vec::new();
2163:     let mut callee_saved_mask: u8 = 0;
2164:     const A64_MOV_X7_X0: u32 = 0xaa00_03e7;
2165:     for sym in included {
2166:         let is_entry = sym.section_index == entry.section_index && sym.address == entry.address;
2167:         let bytes = read_symbol_bytes(elf, sym)?;
2168:         if bytes.is_empty() || bytes.len() % 4 != 0 {
2169:             bail!(
2170:                 "arm64 symbol {} size must be a non-zero multiple of 4",
2171:                 sym.name
2172:             );
```

## efda1c107:kprog/x86/native_lab/native_link/src/main.rs:2678

```text
2676:     align_arm64_blob_to_8(&mut blob);
2677:     let ret_trampoline_word = blob.len() / 4;
2678:     append_u32(&mut blob, A64_MOV_X7_X0);
2679:
2680:     let mut far_tbz: Vec<(object::SectionIndex, u64)> = Vec::new();
2681:     for patch in patches.iter().filter(|p| {
2682:         matches!(
2683:             p.kind,
2684:             Arm64PatchKind::ReturnToTrampoline
2685:                 | Arm64PatchKind::Bl { .. }
2686:                 | Arm64PatchKind::B { .. }
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:385

```text
383:
384: 	if (ctx->native) {
385: 		reg_used = ctx->native->callee_saved_mask;
386: 		goto selected;
387: 	}
388: 	for (i = 0; i < prog->len; i++, insn++) {
389: 		if (insn->dst_reg == BPF_REG_6 || insn->src_reg == BPF_REG_6)
390: 			reg_used |= 1;
391:
392: 		if (insn->dst_reg == BPF_REG_7 || insn->src_reg == BPF_REG_7)
393: 			reg_used |= 2;
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:443

```text
441: 	 * all ARM64 Callee-saved registers in its epilogue.
442: 	 */
443: 	if (ctx->native || ctx->prog->aux->exception_boundary) {
444: 		emit(A64_PUSH(A64_R(19), A64_R(20), A64_SP), ctx);
445: 		emit(A64_PUSH(A64_R(21), A64_R(22), A64_SP), ctx);
446: 		emit(A64_PUSH(A64_R(23), A64_R(24), A64_SP), ctx);
447: 		emit(A64_PUSH(A64_R(25), A64_R(26), A64_SP), ctx);
448: 		emit(A64_PUSH(A64_R(27), A64_R(28), A64_SP), ctx);
449: 		ctx->fp_used = true;
450: 	} else {
451: 		find_used_callee_regs(ctx);
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:451

```text
449: 		ctx->fp_used = true;
450: 	} else {
451: 		find_used_callee_regs(ctx);
452: 		for (i = 0; i + 1 < ctx->nr_used_callee_reg; i += 2) {
453: 			reg1 = ctx->used_callee_reg[i];
454: 			reg2 = ctx->used_callee_reg[i + 1];
455: 			emit(A64_PUSH(reg1, reg2, A64_SP), ctx);
456: 		}
457: 		if (i < ctx->nr_used_callee_reg) {
458: 			reg1 = ctx->used_callee_reg[i];
459: 			/* keep SP 16-byte aligned */
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:609

```text
607: 	ctx->stack_size = ctx->native ? 0 : round_up(prog->aux->stack_depth, 16);
608:
609: 	if (ctx->fp_used) {
610: 		if (ctx->priv_sp_used) {
611: 			/* Set up private stack pointer */
612: 			priv_stack_ptr = prog->aux->priv_stack_ptr + PRIV_STACK_GUARD_SZ;
613: 			emit_percpu_ptr(priv_sp, priv_stack_ptr, ctx);
614: 			emit(A64_ADD_I(1, fp, priv_sp, ctx->stack_size), ctx);
615: 		} else {
616: 			/* Set up BPF prog stack base register */
617: 			emit(A64_MOV(1, fp, A64_SP), ctx);
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:2127

```text
2125: 		goto free_header;
2126: 	ctx.idx += native->len / AARCH64_INSN_SIZE;
2127: 	emit(A64_MOV(1, bpf2a64[BPF_REG_0], A64_R(0)), &ctx);
2128: 	build_epilogue(&ctx, bpf_prog_was_classic(prog));
2129: 	build_plt(&ctx);
2130: 	prog_size = ctx.idx * AARCH64_INSN_SIZE;
2131: 	ex = (void *)image + offset;
2132: 	rw_ex = (void *)rw + offset;
2133: 	for (i = 0; i < native->nr_sites; i++) {
2134: 		rw_ex[i].insn = body + native->sites[i].offset - (u8 *)&ex[i].insn;
2135: 		rw_ex[i].fixup = native->sites[i].fixup;
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/arm64/net/bpf_jit_comp.c:811

```text
809: 	switch (insn->imm) {
810: 	/* lock *(u32/u64 *)(dst_reg + off) <op>= src_reg */
811: 	case BPF_ADD:
812: 		emit(A64_STADD(isdw, reg, src), ctx);
813: 		break;
814: 	case BPF_AND:
815: 		emit(A64_MVN(isdw, tmp2, src), ctx);
816: 		emit(A64_STCLR(isdw, reg, tmp2), ctx);
817: 		break;
818: 	case BPF_OR:
819: 		emit(A64_STSET(isdw, reg, src), ctx);
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/x86/net/bpf_jit_comp.c:3801

```text
3799: 	bool callee_regs[4];
3800: 	for (i = 0; i < ARRAY_SIZE(callee_regs); i++)
3801: 		callee_regs[i] = native->callee_saved_mask & BIT(i);
3802: 	header = bpf_jit_binary_pack_alloc(size + native->nr_sites * sizeof(*ex),
3803: 					   &image, align, &rw_header, &rw,
3804: 					   jit_fill_hole);
3805: 	if (!header)
3806: 		goto out;
3807:
3808: 	p = rw;
3809: 	emit_prologue(&p, image, 0, bpf_prog_was_classic(prog),
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:arch/x86/net/bpf_jit_comp.c:3811

```text
3809: 	emit_prologue(&p, image, 0, bpf_prog_was_classic(prog),
3810: 		      prog->aux->tail_call_reachable, false, false);
3811: 	push_callee_regs(&p, callee_regs);
3812: 	body = image + (p - rw);
3813: 	memcpy(p, native->bytes, native->len);
3814: 	if (bpf_native_relocate(prog, native, p, body)) {
3815: 		bpf_jit_binary_pack_free(header, rw_header);
3816: 		goto out;
3817: 	}
3818: 	p += native->len;
3819: 	pop_callee_regs(&p, callee_regs);
```

## 83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:kernel/bpf/core.c:339

```text
337: }
338:
339: int bpf_prog_calc_tag(struct bpf_prog *fp)
340: {
341: 	size_t size = bpf_prog_insn_size(fp);
342: 	struct bpf_insn *dst;
343: 	bool was_ld_map;
344: 	u32 i;
345:
346: 	dst = vmalloc(size);
347: 	if (!dst)
```
