"""Derive one helper destination extent from decoded instructions and map layout."""
import sys,runpy,json,hashlib
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
obj=Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
sys.argv=['cursor_proof.py',str(root),str(obj),str(out/'prior-cursor-proof.json')]
captured={}
def capture(frame,event,arg):
 if event=='return' and frame.f_code.co_name=='x86_stack_reload_bounds':captured.update(frame.f_locals)
sys.setprofile(capture)
f=runpy.run_path('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round130/cursor_proof.py',run_name='cursor_input')
sys.setprofile(None)
g=f['prove'].__globals__;by=g['by'];isa=g['isa'];parents=g['parents'];ri=g['ri']

def expect(pc,op,args,symbol=None):
 i=by[pc];assert i.mnemonic==op and list(i.operands)==args,(hex(pc),i)
 if symbol:assert i.reloc_symbol==symbol

def equality(root_pc,target,expression,anchor):
 pending=[(target,g['norm'](expression))];seen=set();roots=0;errors=[]
 while pending:
  pc,e=pending.pop()
  if (pc,e) in seen:continue
  seen.add((pc,e))
  if len(seen)>100000:raise ValueError('proof state bound')
  if pc==root_pc:
   e=g['replace'](e,'A',g['norm'](anchor))
   if e:errors.append(dict(P=hex(pc),expression=e,error='root identity'))
   else:roots+=1
   continue
  if not e:continue
  if not parents[pc]:errors.append(dict(P=hex(pc),error='unrooted entry'));continue
  for p in parents[pc]:
   try:pending.append((p,g['backwards'](by[p],e)))
   except ValueError as error:errors.append(dict(P=hex(p),expression=e,error=str(error)))
 return dict(root=hex(root_pc),target=hex(target),proved=not errors and roots>0,states=len(seen),roots=roots,errors=errors)

expect(0x2b,'mov',['rdi','QWORD PTR [rip+0x0]'],'process_call_heap')
expect(0x3a,'call',['3f <generic_retkprobe_event+0x3f>'],'bpf_map_lookup_elem')
expect(0x41,'test',['rax','rax']);expect(0x44,'je',['85d <generic_retkprobe_event+0x85d>'])
expect(0x1e1,'add',['r12','0x90']);expect(0x1f1,'mov',['r15','r12'])
expect(0x1316,'and',['edi','0x3fff']);expect(0x131c,'add',['rdi','r15'])
expect(0x15b8,'mov',['esi','r10d']);expect(0x15c3,'call',['15c8 <generic_retkprobe_event+0x15c8>'],'bpf_probe_read_user')
# These two zero-argument helpers read current-task state and return a
# scalar/pointer. Their frozen source bodies perform no memory write.
original_disjoint=g['call_disjoint']
readonly_helpers={'bpf_get_current_task','bpf_get_current_pid_tgid'}
callback_safe=captured['callback_disjoint'](0x1089,-256)
assert callback_safe
g['call_disjoint']=lambda i,slot: i.reloc_symbol in readonly_helpers or (i.addr==0x1089 and slot==-256 and callback_safe) or original_disjoint(i,slot)
# R15 is the first map lookup result plus the decoded field displacement.
base=equality(0x3f,0x15c3,{'X86_R15':1,'A':-1,'#':-144},{'X86_RAX':1})
# Every path from the mask to the call leaves the destination unchanged
# after its ADD; the independent offset is the zero-extended 14-bit value.
destination=equality(0x131c,0x15c3,{'X86_RDI':1,'X86_R15':-1,'A':-1},{'X86_RDI':1})
# Prove every incoming length passes one of these unsigned native guards.
guards={0x12e7:0x12e0,0x1303:0x12fc};pending=[0x15b8];seen=set();length_roots=set()
while pending:
 pc=pending.pop()
 if pc in seen:continue
 seen.add(pc);assert parents[pc],('unrooted length',hex(pc))
 for p in parents[pc]:
  if p in guards:
   expect(guards[p],'cmp',['r10','0xffe']);expect(p,'ja',['6a9 <generic_retkprobe_event+0x6a9>'])
   assert pc==by[p].end_addr
   assert parents[p]=={guards[p]}
   length_roots.add(p);continue
  i=by[p];assert 'X86_R10' not in dict(i.effects.writes),('length changed',hex(p))
  pending.append(p)
assert length_roots==set(guards)
# The root and mask have their unique native predecessors.
assert parents[0x131c]=={0x1316};assert parents[0x3f]=={0x3a}
metadata=json.loads((obj/'artifacts.json').read_text());shape=next(m for m in metadata['maps'] if m['name']=='process_call_heap')
limit=144+0x3fff+0xffe
assert limit<=shape['value_size']
print('base errors',len(base['errors']),'destination proved',destination['proved'])
report=dict(native_sha256=hashlib.sha256((obj/'trusted_x86.proof.o').read_bytes()).hexdigest(),map=shape,base=base,destination=destination,length_guards=[hex(x) for x in sorted(length_roots)],length_states=len(seen),offset_max=0x3fff,length_max=0xffe,end_exclusive_max=limit,private_slot=[-264,-256],disjoint=base['proved'] and destination['proved'],conditional_extent_fits=True)
# This conclusion uses the ordinary allocation model: the checked map value
# and private frame are distinct allocations, and the write stays in the map.
old=g['call_disjoint']
def with_extent(i,slot):return (i.addr==0x15c3 and slot==-264) or old(i,slot)
g['call_disjoint']=with_extent if base['proved'] and destination['proved'] else old
extended=[g['prove'](t,e,0x1309) for t,e in g['targets']]
report['earlier_identities']=extended
(out/'disjoint-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('conditional map extent:',limit,'<=',shape['value_size'],'; earlier identities:',sum(r['proved'] for r in extended),'/',len(extended))
for r in extended:
 if not r['proved']: print(r['target'],'first error',r['errors'][:1])

def reaching(pc,reg):
 pending=list(parents[pc]);seen=set();found=[]
 while pending:
  p=pending.pop()
  if p in seen:continue
  seen.add(p);i=by[p]
  if reg in dict(i.effects.writes):found.append(dict(P=hex(p),op=i.mnemonic,args=i.operands))
  else:pending.extend(parents[p])
 return sorted(found,key=lambda r:int(r['P'],16))
for pc,reg in [(0x15c3,'X86_R15'),(0x1f1,'X86_R12'),(0x1e1,'X86_R12'),(0x295,'X86_R12')]:print('reaching',hex(pc),reg,reaching(pc,reg))
for st in g['contexts'][0x15c3]:print('R15',repr(st.aliases[ri['X86_R15']]),st.tags[ri['X86_R15']],'cells',[(k,repr(v)) for k,v in st.pointers.items() if k in [-256,-264]])

# The first setup path has an exact map-root equality. The second setup
# path's restore is kept as an explicit proof obligation.
primary=equality(0x3f,0x1e1,{'X86_R12':1,'A':-1},{'X86_RAX':1})
secondary_restore=equality(0x3f,0x1207,{'m-256':1,'A':-1},{'X86_RAX':1})
report['primary_setup']=primary;report['secondary_restore']=secondary_restore
report['provenance_chain']=[dict(P=hex(pc),reg=reg,definitions=reaching(pc,reg)) for pc,reg in [(0x15c3,'X86_R15'),(0x1f1,'X86_R12'),(0x295,'X86_R12')]]
report['source_analysis']=dict(frame=296,states=len(g['states']),private_slot=-264,save_slot=-256)
(out/'disjoint-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('primary setup proved',primary['proved'],'secondary restore errors',len(secondary_restore['errors']))

blocked=[]
for error in base['errors']:
 i=by[int(error['P'],16)];entry=dict(error,P=hex(i.addr),op=i.mnemonic,args=i.operands,symbol=i.reloc_symbol)
 if i.mnemonic=='call':
  entry['destination_definitions']=reaching(i.addr,'X86_RDI')
  size_reg='X86_RDX' if i.reloc_symbol in {'memset','memcpy'} else 'X86_RSI'
  entry['incoming']=[dict(destination_alias=repr(st.aliases[ri['X86_RDI']]),destination_tags=st.tags[ri['X86_RDI']],size_constant=st.constants[ri[size_reg]]) for st in g['contexts'][i.addr]]
 else:
  b,index,scale,off=isa.parse_mem_terms(i.operands[0]);entry['memory']=dict(base=b,index=index,scale=scale,offset=off,width=isa.operand_width(i.operands[0]))
  entry['base_definitions']=reaching(i.addr,b)
 blocked.append(entry)
report['blocked_writes']=blocked
# A conditional disjointness fact never licenses the earlier-root proof.
assert not report['disjoint']
assert all(not r['proved'] for r in report['earlier_identities'])
(out/'disjoint-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('open restore-memory premises:',len(blocked),'calls',sum(e['op']=='call' for e in blocked),'stores',sum(e['op']!='call' for e in blocked))

# Probe the affine proof's dependency on the decoded map copy, cursor
# operation and single-entry destination region.
from dataclasses import replace as change
mutation=[]
old_insn=by[0x4a];by[0x4a]=change(old_insn,operands=('r12','rbx'))
assert not equality(0x3f,0x1e1,{'X86_R12':1,'A':-1},{'X86_RAX':1})['proved']
by[0x4a]=old_insn;mutation.append('map-root register changed')
old_insn=by[0x131c];by[0x131c]=change(old_insn,mnemonic='sub')
assert not equality(0x131c,0x15c3,{'X86_RDI':1,'X86_R15':-1,'A':-1},{'X86_RDI':1})['proved']
by[0x131c]=old_insn;mutation.append('destination add changed to subtract')
assert 0x1309 not in parents[0x15b8]
parents[0x15b8].add(0x1309)
assert not equality(0x131c,0x15c3,{'X86_RDI':1,'X86_R15':-1,'A':-1},{'X86_RDI':1})['proved']
parents[0x15b8].remove(0x1309);mutation.append('alternate entry before destination mask')
report['mutation_counterexamples']=mutation
report['metadata_sha256']=hashlib.sha256((obj/'artifacts.json').read_bytes()).hexdigest()
(out/'disjoint-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('affine premise mutations detected:',len(mutation))

report['readonly_helper_evidence']=[dict(symbol='bpf_get_current_task',source='vendor/linux-framework/kernel/trace/bpf_trace.c',line=755),dict(symbol='bpf_get_current_pid_tgid',source='vendor/linux-framework/kernel/bpf/helpers.c',line=225)]
(out/'disjoint-proof.json').write_text(json.dumps(report,indent=2)+'\n')

report['callback_summary']=dict(P='0x1089',slot=-256,disjoint=callback_safe,analysis='x86_stack_reload_bounds.callback_disjoint')
report['nonstack_summary']=dict(P='0x15c3',register='X86_R15',proved=captured['nonstack'](0x15c3,'X86_R15'),scope='This summary does not establish the exact map-base equality used by the extent proof.')
(out/'disjoint-proof.json').write_text(json.dumps(report,indent=2)+'\n')
