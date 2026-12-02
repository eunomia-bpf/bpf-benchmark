from pathlib import Path
import sys
changes = {
    'kprog/x86/micro-prog/generate_micro_sim_proofs.py': [
        ("lines.append(f'extern const void {symbol} __ksym;')",
         "lines.append(f'extern const __u64 {symbol} __ksym;')"),
    ],
    'kprog/libnativeloader/src/native_loader_trusted.cpp': [
        ('// KERNEL_DATA_SYMBOLS). B declares each as an untyped ksym and takes its kallsyms address.',
         '// KERNEL_DATA_SYMBOLS). Typed declarations retain their kernel BTF identity in B.'),
        ('''                if (variable_id > 0 && declared == 0) {''',
         '''                if (variable_id > 0 && declared != 0) {
                    const auto *kernel = kernel_types();
                    const int id = btf__find_by_name_kind(kernel, name, BTF_KIND_VAR);
                    const auto *target = id > 0 ? btf__type_by_id(kernel, id) : nullptr;
                    if (!target || bpf_core_types_are_compat(declaration_btf.get(), declared,
                            kernel, target->type) <= 0)
                        fail("typed source proof variable differs from vmlinux: " + std::string(name));
                    bpf_insn &low = proof[offset / sizeof(bpf_insn)], &high = proof[offset / sizeof(bpf_insn) + 1];
                    if (symbol.st_shndx != SHN_UNDEF ||
                        (GELF_ST_BIND(symbol.st_info) != STB_GLOBAL && GELF_ST_BIND(symbol.st_info) != STB_WEAK) ||
                        relocation.r_addend || low.code != (BPF_LD | BPF_DW | BPF_IMM) ||
                        low.src_reg || low.off || low.imm ||
                        high.code || high.dst_reg || high.src_reg || high.off || high.imm)
                        fail("invalid typed source proof variable relocation");
                    low.src_reg = BPF_PSEUDO_BTF_ID;
                    low.imm = id;
                    continue;
                }
                if (variable_id > 0 && declared == 0) {'''),
    ],
}
for name, edits in changes.items():
    p = Path(name)
    s = p.read_text()
    for old, new in edits:
        if sys.argv[1] == 'remove':
            old, new = new, old
        assert s.count(old) == 1, (name, old)
        s = s.replace(old, new)
    p.write_text(s)
