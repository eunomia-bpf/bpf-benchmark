import sys,importlib.util,json
from pathlib import Path
from dataclasses import replace
r=Path('/var/tmp/kprog-worktrees/kprog-copyhelper168');sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('regionisa',r/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
a,functions,end,_=m.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper158/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
from verifier_shaping import x86_byte_copy_pairs,append_x86_byte_copy_pair,x86_stack_reload_bounds,x86_cursor_reconstruction,x86_scalar_progress_adds,append_x86_scalar_progress_load
states={};edges=set();m.check_definedness([*a,*(i for b in functions.values() for i in b)],{},end,m,packet_abi=False,incoming_states=states,cfg_edges=edges)
facts=set();memory={};x86_stack_reload_bounds(a,states,isa=m,subfunctions=functions.values(),count_disjoint=facts,scalar_memory=memory)
c=x86_cursor_reconstruction(a,states,edges,facts,isa=m)
cmps={};loads={};tests={};e={}
x86_scalar_progress_adds(a,states,edges,facts,memory,{v['progress'] for v in c.values()},isa=m,comparisons=cmps,loads=loads,tests=tests,evidence=e)
assert 0x4287 in cmps and 0x4406 in loads and 0x43c1 in tests
assert 0x1100 not in loads and 0x10fb not in loads
assert any('call ABI register definition' in error for node in e['graph'].values() for error in node.get('errors', []))
pairs=x86_byte_copy_pairs(a,isa=m,width=32);assert 0x4442 in pairs,pairs
n=next(n for n,i in enumerate(a) if i.addr==0x4442);triple=a[n-1:n+2]
negative=0
for pc in [triple[1].addr,triple[2].addr]:
 assert not x86_byte_copy_pairs(triple,isa=m,width=32,incoming={pc});negative+=1
for at in [1,2]:
 bad=triple.copy();bad[at]=replace(bad[at],locked=True);assert not x86_byte_copy_pairs(bad,isa=m,width=32);negative+=1
for at,op in [(0,['rcx','rax']),(1,['esi','DWORD PTR [rdx+rcx*2]']),(2,['DWORD PTR [rdi+rcx*1]','ecx'])]:
 bad=triple.copy();bad[at]=replace(bad[at],operands=op);assert not x86_byte_copy_pairs(bad,isa=m,width=32);negative+=1
# The scalar graph rejects every candidate reached from an unresolved entry.
neg={};x86_scalar_progress_adds(a,states,edges,facts,memory,{v['progress'] for v in c.values()},isa=m,loads=neg,incoming=set(loads));assert not neg;negative+=len(loads)
# Source pointer tags cannot be erased by a scalar-word specialization.
initial=next(i for i in a if i.addr==0x18)
tagged=[replace(i,operands=[i.operands[0],'rsp']) if i.addr==0x18 else i for i in a]
neg={};x86_scalar_progress_adds(tagged,states,edges,facts,memory,{v['progress'] for v in c.values()},isa=m,comparisons=neg);assert 0x4287 not in neg;negative+=1
body=[];append_x86_byte_copy_pair(body,pairs[0x4442],isa=m,width=32);body='\n'.join(body)
assert body.count('KPROG_X86_MEM_LOAD(')==1 and body.count('KPROG_X86_MEM_STORE(')==1
assert body.index('MEM_LOAD')<body.index('WRITE_REG_WIDTH')<body.index('MEM_STORE')
transitions=0
for width in [8,16,32]:
 for src in range(8):
  for dst in range(8):
   for value in [0,1,(1<<width)-1,1<<(width-1)]:
    size=width//8;old=bytearray(range(16));old[src:src+size]=value.to_bytes(size,'little');new=old[:]
    decoded=int.from_bytes(old[src:src+size],'little');old[dst:dst+size]=decoded.to_bytes(size,'little')
    folded=int.from_bytes(new[src:src+size],'little');new[dst:dst+size]=folded.to_bytes(size,'little')
    assert new==old and folded==decoded and folded>>width==0;transitions+=1
out=dict(comparisons={hex(k):v for k,v in cmps.items()},loads={hex(k):v for k,v in loads.items()},tests={hex(k):v for k,v in tests.items()},dword_pairs={hex(k):v[:5] for k,v in pairs.items()},negative_cases=negative,ordered_transitions=transitions,proof=e)
Path('/workspaces/kprog-raw/copyhelper158/proof.json').write_text(json.dumps(out,indent=2)+'\n')
print('proved',len(cmps),'comparisons',len(loads),'reloads',len(tests),'tests;',len(pairs),'dword pairs;',negative,'negative cases;',transitions,'transitions')

# A helper return must stop the reaching-definition proof even when CALL
# only explicitly writes RSP. Callee-saved scalar words still qualify.
from types import SimpleNamespace as NS
regnames=list(dict.fromkeys(x[0] for x in m.REGS.values())); ri={r:n for n,r in enumerate(regnames)}
tags=[511]*len(regnames);tags[ri['X86_RSP']]=16
aliases=[None]*len(regnames);aliases[ri['X86_RSP']]=-16
st=NS(tags=tuple(tags),aliases=tuple(aliases),constants=(None,)*len(regnames),cell_tags={})
def op(pc,mnemonic,args,writes=(),symbol=None):
 return NS(addr=pc,mnemonic=mnemonic,operands=args,reloc_symbol=symbol,effects=NS(writes=writes),raw=mnemonic+' '+','.join(args))
abi_cases=[]
for reg in ['rax','rcx','rdx','rsi','rdi','r8','r9','r10','r11','rbx','r12']:
 r=m.reg_info(reg)[0]
 seq=[op(0,'mov',[reg,'1'],((r,(1<<64)-1),)),op(1,'call',['1'],(('X86_RSP',(1<<64)-1),),'bpf_map_lookup_elem'),op(2,'mov',['QWORD PTR [rsp]',reg]),op(3,'mov',['rdi','QWORD PTR [rsp]'],(('X86_RDI',(1<<64)-1),))]
 selected={};ev={}
 x86_scalar_progress_adds(seq,{((),i.addr):st for i in seq},{(0,1),(1,2),(2,3)},set(),{'location':lambda i,a:-16,'callback_disjoint':lambda p,s:False},set(),isa=m,loads=selected,evidence=ev)
 assert (3 in selected)==(reg in {'rbx','r12'}),reg
 abi_cases.append(dict(register=reg,scalar_reload=3 in selected))
Path('/workspaces/kprog-raw/copyhelper158/abi-cases.json').write_text(json.dumps(abi_cases,indent=2)+'\n')
print('helper ABI cases',len(abi_cases))

# Each fallback preserves its original decoded native operation, including recovery.
for width in (8,16,32):
 ps=x86_byte_copy_pairs(a,isa=m,width=width)
 assert ps
 for pc,pair in ps.items():
  out=[];append_x86_byte_copy_pair(out,pair,isa=m,width=width);text='\n'.join(out)
  assert '&&' not in text.split('} else {')[0]
  assert text.index('KPROG_X86_MEM_LOAD(')<text.index('KPROG_X86_MEM_STORE(')
  assert text.count('} else {')==2
  assert text.index(m.c_comment(pair[-2].raw))<text.index(m.c_comment(pair[-1].raw))
print('independent dispatch cases checked for all residual pairs')

# Distinct-register normalization must retain its source and cannot be bypassed.
ps=x86_byte_copy_pairs(a,isa=m,width=8)
assert 0x1252 in ps
pair=ps[0x1252]
assert pair[3:5]==('X86_RAX','X86_RCX')
n=next(n for n,i in enumerate(a) if i.addr==0x1252)
triple=a[n-1:n+2]
for entry in [triple[1].addr,triple[2].addr]:
 assert not x86_byte_copy_pairs(triple,isa=m,width=8,incoming={entry})
for operands in [['rax','rcx'],['ax','cx'],['eax','cx'],['eax','5']]:
 bad=triple.copy();bad[0]=replace(bad[0],operands=operands)
 assert not x86_byte_copy_pairs(bad,isa=m,width=8)
out=[];append_x86_byte_copy_pair(out,pair,isa=m,width=8);text='\n'.join(out)
assert 'X86_SIM_L_READ_REG(X86_RAX)' in text
assert 'X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_byte_value, X86_WIDTH_32)' in text
assert text.count('KPROG_X86_MEM_LOAD(')==1 and text.count('KPROG_X86_MEM_STORE(')==1
assert ' & ' not in text
print('distinct-register byte normalization: measured site, six rejected cases, unchanged offset and width')

from verifier_shaping import x86_bounded_pair_initializer
init=x86_bounded_pair_initializer(a,0xc35,-200,-232,memory,isa=m)
assert init is not None
assert init['values']==(4086,4096)
Path('/workspaces/kprog-raw/copyhelper168/initializer-check.json').write_text(json.dumps(init,indent=2)+'\n')
print('generator initializer:',init['affine_states'],'affine states,',init['definition_states'],'definition states')

from verifier_shaping import x86_bounded_pair_aliases
regions={'base':(-232,8),'cursor':(-200,8),'remaining':(-192,4)}
allowed={0xc0c:'base',**{p:'cursor' for p in [0xc2c,0xfce,0xfe5,0x1000,0x103f]},0xc35:'remaining',0xf5f:'remaining'}
callbacks={0x1089:{**{p:'cursor' for p in [0x4be8,0x4c31,0x4c7c]},0x4b6e:'remaining'}}
aliases=x86_bounded_pair_aliases([i for i in a if 0xb61<=i.addr<=0x10c4],states,regions,allowed,memory,isa=m,callbacks=callbacks)
assert aliases is not None
Path('/workspaces/kprog-raw/copyhelper168/alias-check.json').write_text(json.dumps(aliases,indent=2)+'\n')
assert x86_bounded_pair_aliases([i for i in a if 0xb61<=i.addr<=0x10c4],states,regions,{k:v for k,v in allowed.items() if k!=0xf5f},memory,isa=m,callbacks=callbacks) is None
assert x86_bounded_pair_aliases([i for i in a if 0xb61<=i.addr<=0x10c4],states,regions,allowed,memory,isa=m,callbacks={0x1089:{}}) is None
print('generator aliases:',len(aliases['writes']),'classified writes/calls; two unclassified-update cases rejected')
