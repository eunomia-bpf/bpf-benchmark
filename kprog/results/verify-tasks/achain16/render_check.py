from pathlib import Path
import sys,json,shutil
W=Path('/var/tmp/kprog-worktrees/kprog-achain16');sys.path[:0]=[str(W/'kprog/arm64'),str(W/'kprog')]
import trusted_specializer as t
D=Path('/var/tmp/kprog-tmp/achain16/inspect');D.mkdir(parents=True,exist_ok=True);r=Path('/workspaces/kprog-raw/achain15');src=next((r/'generated-flags').glob('*/trusted_arm64.proof.o'));shutil.copyfile(src,D/'trusted_arm64.proof.o')
fs,ro=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64','trace_security_kernel_post_read_file','raw'),D)
meta=json.loads(Path(Path('/workspaces/kprog-raw/achain13/request.tsv').read_text().split('\t')[5]).read_text());text=t.gen.render_program('trusted_arm64','trace_security_kernel_post_read_file',fs,t.context_kind(meta['prog_type']),rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']])
for body in fs.values():
 for i,v in enumerate(body):
  if v.addr==0x2a30:print('native pattern',[(hex(j.addr),j.mnemonic,j.operands) for j in body[i:i+7]])
print('before',[l.strip() for l in text.splitlines() if 'CMP_BRANCH(ARM64_OP_CMP_REG, ARM64_X14, ARM64_X8,' in l])
a=t.arm64_masked_ranges(text,fs,isa=t.gen);print('flag rewrites',a.count('__u64 __a64_join_z'));(D/'source.c').write_text(a)

print('joined field branch rewritten', '__u64 __a64_join_z' in a[a.index('arm64_l_290c:'):a.index('arm64_l_2914:')])
