from pathlib import Path
import collections,gzip,hashlib,json,sys
sys.path.insert(0,'kprog/x86');import trusted_specializer as spec
from verifier_shaping import x86_dead_join_registers,x86_dead_join_values
G=spec.gen;R=Path('/workspaces/kprog-raw/xlsframe112');P=Path('/workspaces/kprog-raw/xlsframe109/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.proof.o')
insns,functions,exit_addr,rodata=G.parse_native_linked_program('trusted_x86',P.parent);dead=x86_dead_join_registers(insns,isa=G,exit_addr=exit_addr);by={i.addr:i for i in insns};following={a.addr:b.addr for a,b in zip(insns,insns[1:])};FULL=(1<<64)-1
observed=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe111/measured-region.json').read_text())
sites=[]
for pc,b in [(0x349a,194865),(0x3920,256423)]:
 state=next(r for r in observed['incoming_states'] if r['B']==b);witnesses=[]
 for reg in dead[pc]:
  queue=[(pc,FULL)];seen=set();kills={};visited=[]
  while queue:
   addr,bits=queue.pop()
   if (addr,bits) in seen:continue
   seen.add((addr,bits));i=by[addr];assert not dict(i.effects.reads).get(reg,0)&bits,(reg,hex(addr),'read before overwrite')
   assert i.mnemonic not in ['call','ret'],(reg,hex(addr),'observable boundary')
   written=dict(i.effects.writes).get(reg,0);remaining=bits&~written
   if written&bits:kills[addr]=dict(P=hex(addr),instruction=i.raw,written_bits=hex(written))
   if not remaining:continue
   children=[following.get(addr,exit_addr)]
   if i.mnemonic.startswith('j'):
    target=i.reloc_target if i.reloc_target is not None else G.branch_target(i.operands[0]);children=[target]+([] if i.mnemonic=='jmp' else children)
   assert all(c in by for c in children),(reg,addr,'external edge')
   queue.extend((c,remaining) for c in children)
  witnesses.append(dict(register=reg,visited_instructions=len(seen),first_overwrites=sorted(kills.values(),key=lambda x:int(x['P'],16))))
 sites.append(dict(P=hex(pc),retained_B=b,instruction=by[pc].raw,retained_visits=state['visits'],explicit_arrivals=state['explicit_incoming_observations'],distinct_samples=len(state['samples']),varying_machine_fields=list(state['varying_fields']),dead_GPRs=dead[pc],overwrite_witnesses=witnesses))
 shaped=x86_dead_join_values(f'\nx86_l_{pc:x}:\nORIGINAL_OPERATION\n',insns,isa=G,exit_addr=exit_addr)
 assert all(f'WRITE_REG_WIDTH({reg}, 0ULL' in shaped for reg in dead[pc]);assert shaped.index('ORIGINAL_OPERATION')>shaped.index('WRITE_REG_WIDTH')
report=dict(request='post-LSEu4v',baseline_source='66f6bfbcb9b9c0e2952abde7be6fd03b232280ed',candidate_source='e006bfb48db4c63c38a8ff28618195e61d31791e',proof_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),native_instructions=len(insns),missing_effects=sum(i.effects is None for i in insns),subfunctions=len(functions),indirect_branches=sum(G.is_indirect_branch(i) for i in insns),joins=len(dead),joins_with_dead_values=sum(bool(r) for r in dead.values()),cleared_register_values=sum(len(r) for r in dead.values()),sites=sites,limits=['Incoming samples distinguish machine registers and saved cells; they do not identify a unique source register for each machine field.','The source witnesses prove dead native values, not a reduction of checker states. The changed B requires its own indexed verdict.','Calls, returns and unknown CFG edges observe all GPRs; bit masks preserve partial-register uses.'])
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('native instructions',len(insns),'joins',len(dead),'joins with dead values',report['joins_with_dead_values'],'cleared values',report['cleared_register_values'])
for row in sites:
 print(row['P'],'dead',','.join(row['dead_GPRs']))
 for w in row['overwrite_witnesses']:print(' ',w['register'],'overwritten at',','.join(k['P'] for k in w['first_overwrites']))
