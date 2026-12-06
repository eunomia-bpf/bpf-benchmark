from pathlib import Path
import sys,json,re
W=Path('/var/tmp/kprog-worktrees/kprog-xframe114');R=Path('/workspaces/kprog-raw/xframe112'); OUT=Path('/workspaces/kprog-raw/xframe114')
sys.path.insert(0,str(W/'kprog/x86'));import trusted_specializer as spec
gen=spec.gen
D=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'
ins,functions,exit_addr,rodata=gen.parse_native_linked_program('trusted_x86',D)
meta=json.loads(Path((R/'pilot.tsv').read_text().strip().split('\t')[5]).read_text())
original=gen.check_definedness; facts=[]
def check(*args,**kwargs):
 result=original(*args,**kwargs);regs=(*dict.fromkeys(v[0] for v in gen.REGS.values()),'X86_XMM0')
 returns={i.addr for block in functions.values() for i in block if i.mnemonic=='ret'}
 for (context,pc),state in kwargs['incoming_states'].items():
  if pc not in returns:continue
  rsp=state.aliases[regs.index('X86_RSP')]
  facts.append(dict(P=hex(pc),context=[hex(p) for p in context],SP=repr(rsp),saved_return=repr(state.pointers.get(rsp)),dispatch=[hex(p) for p in sorted(kwargs['return_sites_by_pc'].get(pc,()))]))
 return result
gen.check_definedness=check
regs=(*dict.fromkeys(v[0] for v in gen.REGS.values()),'X86_XMM0')
saved_fixed_return=gen.fixed_stack_return
rendered_origins=[]
def observe_return(insn,states,stack_storage,dispatch):
 result=saved_fixed_return(insn,states,stack_storage,dispatch)
 if result is not None:
  origins={}
  for state in states:
   sp=state.aliases[regs.index('X86_RSP')]
   origins.setdefault(str(sp),[]).append(repr(state.pointers.get(sp)))
  rendered_origins.append(dict(P=hex(insn.addr),origins=origins,
    assignments=[line.strip() for line in result if 'native saved return' in line]))
 return result
gen.fixed_stack_return=observe_return
text=gen.render_program('trusted_x86',ins,functions,kind='raw',exit_addr=exit_addr,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']])
text=spec.x86_affine_ranges(text,[ins,*functions.values()],isa=gen)
text=text.replace('#include \"../x86_sim_local_bpf.h\"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
text=text.replace('\n'+'x86_l_','\n'+'\n'.join(spec.x86_range_identity_declarations())+'x86_l_',1)
import hashlib
print('rendered sha256',hashlib.sha256(text.encode()).hexdigest())
scratch=Path('/var/tmp/kprog-tmp/xframe114');scratch.mkdir(parents=True,exist_ok=True);(scratch/'rendered-return.c').write_text(text)
lines=text.splitlines(); rows=[];pc=None
for i,line in enumerate(lines):
 m=re.search(r'/\* 0x([0-9a-f]+):',line)
 if m:pc=hex(int(m[1],16))
 if ('X86_SIM_L_STACK_RELEASE(-96LL)' in line or 'x86_sim_ret_dispatch_' in line or 'switch (__x86_sim_ret_addr)' in line):
  rows.append(dict(line=i+1,P=pc,text=line.strip(),nearby=lines[max(0,i-2):i+5]))
(OUT/'return-dispatch-analysis.json').write_text(json.dumps(dict(source_commit='d73f0bc4c7',line_count=len(lines),facts=facts,mappings=rows),indent=2)+'\n')
print('rendered lines',len(lines),'return contexts',len(facts),'dispatch mappings',len(rows))
for r in rows:
 if abs(r['line']-9436)<8 or 'STACK_RELEASE(-96' in r['text']:print(r['line'],r['P'],r['text'])

(OUT/'reconstructed-return-origins.json').write_text(json.dumps(rendered_origins,indent=2)+'\n')
print('proved origin assignments',sum(len(x['assignments']) for x in rendered_origins))
