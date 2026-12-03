from pathlib import Path
import ast, hashlib, json, subprocess
M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy22');R=Path('/workspaces/kprog-raw/atetcopy22');S=M/'vendor/linux-framework';C=Path('/workspaces/.agent-state/kprog-ck/build-arm64/.config');old=M/'kprog/results/verify-tasks/atetcopy'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
row=(old/'continuation19-requests.tsv').read_text().strip().split('\t')
ident=json.loads((old/'continuation19-artifacts.json').read_text())
assert h(Path(row[4]))==ident['native_sha256'] and h(Path(row[5]))==ident['metadata_sha256']
config=C.read_text();assert 'CONFIG_ARM64_VA_BITS=48\n' in config and '# CONFIG_KASAN is not set\n' in config
image=Path('/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image')
assert h(image)=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
base_min=(1<<64)-(1<<48);base_max=(1<<64)-(1<<30)-1
lo=base_min+144;hi=base_max+16383+144
assert 1<<63 <= lo <= hi < 1<<64
# Complete ADDS flags, not just its N consumer, over this closed interval.
assert hi < 1<<64 and hi != 0 and (lo>>63)==(hi>>63)==1
ast.parse((W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py').read_text())
subprocess.run(['git','diff','--check'],cwd=W,check=True)
parts=[('arch/arm64/include/asm/memory.h',37,66),('arch/arm64/include/asm/pgtable.h',18,29),('kernel/bpf/arraymap.c',31,48),('kernel/bpf/arraymap.c',253,262),('kernel/bpf/syscall.c',577,588),('mm/percpu-vm.c',333,351),('mm/percpu.c',2947,2975),('mm/percpu.c',3304,3323)]
texts=[]
for p,a,b in parts:
 lines=(S/p).read_text().splitlines();texts.append(p+'\n'+'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,b)))
for p,a,b in [('kprog/arm64/arm64_sim_local_bpf.h',1944,1945),('kprog/arm64/arm64_sim_local_bpf.h',1969,1978)]:
 lines=(W/p).read_text().splitlines();texts.append(p+'\n'+'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,b)))
(R/'receipt/source-context.txt').write_text('\n\n'.join(texts)+'\n')
rec=dict(task='atetcopy22',request=row[2],application=row[1],source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip(),kernel_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=S,text=True).strip(),build_config_sha256=h(C),Image_sha256=h(image),spark1_Image_sha256='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265',spark1_Image_path='/home/yunwei37/kprog-arm64/Image',live_image_check='Windows OpenSSH read-only sha256sum',config=dict(VA_BITS=48,page_shift=12,KASAN=False,SMP=True),map_shape=dict(map_type=6,key_size=4,value_size=25632,max_entries=1),allocation_path=['percpu_array_map_lookup_elem: this_cpu_ptr(array->pptrs[index])','bpf_array_alloc_percpu -> bpf_map_alloc_percpu -> __alloc_percpu_gfp','embedded first chunk: memblock virtual linear map','dynamic chunk: pcpu_get_vm_areas, VMALLOC_START..VMALLOC_END'],domain=dict(base_min=hex(base_min),base_max=hex(base_max),base_max_reason='linear PAGE_END is -2^47; VMALLOC_END is below VMEMMAP_END=-1GiB',offset_min=0,offset_max=16383,adds_immediate=144,result_min=hex(lo),result_max=hex(hi),NZCV=[1,0,0,0],PL=False,TBZ_bit63_taken=False),domain_scope='target nonnull allocated map-value base plus this bounded offset; not every value carrying MAP_VALUE after arbitrary arithmetic',P_sha256=ident['P_sha256'],native_sha256=h(Path(row[4])),metadata_sha256=h(Path(row[5])),retained_load_verification_tool_commit=ident['verify_tool_commit'],current_verification_tool_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify'],cwd=W,text=True).strip(),retained_refusal=dict(B_index=4142,processed=17209,stack=392,refusal=ident['refusal']),new_generations=0,new_loads=0,counts_before=dict(tetragon=dict(accepted=0,refused=16)),counts_after=dict(tetragon=dict(accepted=0,refused=16)),classification='translation limitation; no P-side safety classification')
(R/'receipt/domain.json').write_text(json.dumps(rec,indent=2)+'\n')
(R/'receipt/proof-base-writes.txt').write_bytes((R/'proof-base-writes.txt').read_bytes())
(R/'receipt/audit.py').write_bytes((R/'audit.py').read_bytes())
print(json.dumps(dict(domain=rec['domain'],Image_sha256=rec['Image_sha256'],new_loads=0),indent=2))
