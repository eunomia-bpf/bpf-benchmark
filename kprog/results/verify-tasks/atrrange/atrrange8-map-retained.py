from pathlib import Path
import subprocess,sys,types,re,json,hashlib
from collections import OrderedDict
M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-atrrange8');D=Path('/workspaces/kprog-raw/atrrange/atrrange8');G=Path('/workspaces/kprog-raw/atrrange/atrrange6/gen-v5/arm64_qemu_corpus_19700101_000002_713901-post-RWetOk')
base='694de620c9bb314224566dbc63c79e61fa249477'; path='kprog/arm64/micro-prog/generate_micro_sim_proofs.py'
old=subprocess.check_output(['git','-C',str(M),'show',base+':'+path],text=True)
patch=(M/'kprog/results/verify-tasks/atrrange/atrrange7-candidate.patch').read_text();part=patch.split('diff --git a/'+path+' b/'+path+'\n')[1]
lines=old.splitlines(keepends=True); result=[]; consumed=0
hunks=list(re.finditer(r'^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@.*\n',part,re.M))
for n,h in enumerate(hunks):
 start=int(h[1])-1;result.extend(lines[consumed:start]);consumed=start
 for l in part[h.end():hunks[n+1].start() if n+1<len(hunks) else len(part)].splitlines(keepends=True):
  if l.startswith(' '):assert lines[consumed]==l[1:];result.append(l[1:]);consumed+=1
  elif l.startswith('-'):assert lines[consumed]==l[1:];consumed+=1
  elif l.startswith('+'):result.append(l[1:])
result.extend(lines[consumed:]);code=''.join(result)
expected=json.load(open(M/'kprog/results/verify-tasks/atrrange/atrrange7-source.json'))['source_sha256'][path]
assert hashlib.sha256(code.encode()).hexdigest()==expected
sys.path[:0]=[str(W/'kprog/arm64/micro-prog'),str(W/'kprog')]
g=types.ModuleType('retained_renderer');g.__file__=str(W/path);sys.modules[g.__name__]=g;exec(compile(code,g.__file__,'exec'),g.__dict__)
functions,rodata=g.parse_native_linked_program(g.Bench('trusted_arm64','trace___debugfs_create_file','raw'),G)
meta=json.load(open('/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_713901/details/shim-logs/kprog-verdicts/post-RWetOk/metadata.json'))
c=g.render_program('trusted_arm64','trace___debugfs_create_file',functions,'raw',rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in json.load(open(G/'artifacts.json'))['maps']])
cl=c.splitlines();info=json.load(open(D/'B65012-line-info.json'))
checks=[dict(B=r['B'],line=r['line'],matches=cl[r['line']-1]==r['text']) for r in info]
assert all(r['matches'] for r in checks),checks
index=3016-1; comment=next(l for l in reversed(cl[:index]) if '/* 0x' in l);addr=int(re.search(r'/\* 0x([a-f0-9]+)',comment)[1],16)
ins=[i for body in functions.values() for i in body];ix=next(i for i,x in enumerate(ins) if x.addr==addr)
window=ins[ix-10:ix+4]
evidence={'request':'post-RWetOk','B_instruction':65012,'generated_line':3016,'P_proof_address':hex(addr),'renderer_base':base,'renderer_sha256':expected,'btf_line_matches':len(checks),'P_window':[dict(addr=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in window],'generated_window':cl[index-35:index+7]}
(D/'mapped-store.json').write_text(json.dumps(evidence,indent=2)+'\n')
print('post-RWetOk: B65012 maps to proof P '+hex(addr)+'; '+str(len(checks))+' nearby embedded source records match reconstructed renderer')
print('P predecessor operation kinds:',','.join(i.mnemonic for i in window))
# Inspect why this exact shifted slice did not take the saved candidate path.
shift=next(i for i in ins if i.addr==addr-20);load=next(i for i in ins if i.addr==addr-24)
branch_sources=[]
for i in ins:
 if i.mnemonic.startswith('b.') or i.mnemonic=='b': target=g.branch_target(i.operands[0])
 elif i.mnemonic in {'cbz','cbnz'}: target=g.branch_target(i.operands[1])
 elif i.mnemonic in {'tbz','tbnz'}: target=g.branch_target(i.operands[2])
 else: continue
 if target in {shift.addr,shift.addr+4,shift.addr+8}:branch_sources.append(dict(source=hex(i.addr),target=hex(target),op=i.mnemonic))
from elftools.elf.elffile import ELFFile
native=Path('/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_713901/details/shim-logs/kprog-verdicts/post-RWetOk/generated/request.native.o')
with native.open('rb') as f:
 e=ELFFile(f); sym=e.get_section_by_name('.symtab').get_symbol_by_name('trace___debugfs_create_file')[0]; start=sym['st_value']
original=g.parse_flat_instructions(subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(native)],text=True))
by_addr={i.addr:i for i in original}
# The proof uses function-relative addresses for this unchanged body.
matched=[]
for i in window:
 j=by_addr.get(start+i.addr)
 matched.append(dict(proof=hex(i.addr),native=hex(start+i.addr),mnemonic_match=bool(j and i.mnemonic==j.mnemonic),operands_match=bool(j and i.operands==j.operands)))
evidence.update(native_function_base=hex(start),native_store_address=hex(start+addr),native_window_matches=matched,incoming_guard_branches=branch_sources)
(D/'mapped-store.json').write_text(json.dumps(evidence,indent=2)+'\n')
print('native P store '+hex(start+addr)+'; incoming guard branches '+json.dumps(branch_sources))
print('native instruction-kind matches',sum(x['mnemonic_match'] for x in matched),'/',len(matched))
