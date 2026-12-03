import argparse,gzip,hashlib,json,re,sys
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--repo',required=True)
p.add_argument('--out',required=True)
a=p.parse_args()
sys.path.insert(0,str(Path(a.repo)/'kprog/x86'))
import trusted_specializer as t
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
prior=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xfacomplex7/native-evidence.json').read_text())
configs=[('post-0s9h2j',0,13433,97173,[(0x25,0x33),(0x160,0x171),(0x2a2,0x2a7),(0x315,0x31a),(0x9c7,0x9d3),(0xa0a,0xa3c),(0x1685,0x1697),(0x16c8,0x16ed),(0x1706,0x170c),(0x171f,0x172d),(0x174a,0x1751),(0x178f,0x17c8)]),('post-5K7kE9',0x5c,13402,98706,[(0x25,0x33),(0x1b8,0x1c9),(0x2fa,0x2ff),(0x36d,0x372),(0xa23,0xa2f),(0xa66,0xa98),(0x16e1,0x16f3),(0x1724,0x1749),(0x1762,0x1768),(0x177b,0x1789),(0x17a6,0x17ad),(0x17eb,0x1824)])]
rows=[];text=[]
for rid,shift,bindex,checkpoint_line,ranges in configs:
 prod=Path('/workspaces/kprog-raw/xfacomplex4/gen3')/('x86_kvm_corpus_20261201_164031_677736-'+rid)
 proof=prod/'trusted_x86.proof.o'
 sha=hashlib.sha256(proof.read_bytes()).hexdigest()
 old=next(x for x in prior if x['request_id']==rid)
 assert sha==old['candidate3_proof_sha256']
 ins,subs,end,ro=t.gen.parse_native_linked_program('trusted_x86',prod)
 bypc={i.addr:i for i in ins+sum(subs.values(),[])}
 for pc,op,operand in [(0x16c8,'mov','rdx,r15'),(0x16cb,'xor','ecx,ecx'),(0x16cf,'inc','rcx'),(0x16d2,'inc','rdx'),(0x16d5,'cmp','rcx,rbp'),(0x16dc,'lea','rdi,[rcx+rsi*1]'),(0x16e0,'cmp','rdi,rbp'),(0x16ed,'movsx','r8d,BYTE PTR [rdx+rsi*1]'),(0x1799,'inc','rdx'),(0x17bf,'cmp','BYTE PTR [rdx+rsi*1],dil')]:
  i=bypc[pc+shift]
  assert (i.mnemonic,','.join(i.operands).split(' <')[0])==(op,operand),(rid,hex(pc+shift))
 selected=[f'{hex(i.addr)} {i.mnemonic} '+','.join(i.operands).split(' <')[0] for i in sorted(bypc.values(),key=lambda x:x.addr) if any(lo<=i.addr<=hi for lo,hi in ranges)]
 text.extend([rid,'P instructions from '+str(proof),*selected,''])
 log=Path('/workspaces/kprog-raw/xfacomplex6/verdicts16g')/('x86_kvm_corpus_20261201_164031_677736-'+rid+'.log.gz')
 tail=[];state=None
 with gzip.open(log,'rt') as f:
  for n,line in enumerate(f,1):
   if n==checkpoint_line:state=line.rstrip()
   tail.append((n,line.rstrip()))
   if len(tail)>34:tail.pop(0)
 assert state and 'R9=map_value(map=process_call_he,ks=4,vs=25632' in state
 fields={}
 for key in ['R9','fp-200','fp-216']:
  m=re.search(r'(?<!\S)'+re.escape(key)+r'=(.*?)(?= (?:R\d+|fp-\d+|refs)=|$)',state)
  assert m,key
  fields[key]=m.group(1)
 assert 'umax=0xffffffff' in fields['fp-200']
 count=int(fields['fp-216'])
 off=int(re.search(r'off=(\d+)',fields['R9']).group(1))
 assert off-count==0x94
 text.extend([f'Retained log checkpoint line {checkpoint_line}:',*[f'{k}={v}' for k,v in fields.items()],f'R9 fixed offset - scan = {off-count} = 0x94 = 0x90 + 4','Retained refusal window:',*[f'{n}: {line}' for n,line in tail],''])
 body='\n'.join(line for _,line in tail)
 assert f'{bindex}:' in body and 'Processed 16777217 insn' in body
 rows.append(dict(request_id=rid,disposition='P-side missing map-value bound on advancing scan dereferences',proof=str(proof),proof_sha256=sha,native_sha256=old['native_sha256'],retained_log=str(log),retained_log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),retained_verification_commit='c6db3ef927932077af2c9cbe7b9507c483d222f9',accepted_before=0,accepted_after=0,new_loads=0,retained_B_refusal=bindex,processed_instructions=16777217,map_value_size=25632,checkpoint_line=checkpoint_line,checkpoint_fields=fields,masked_offset_range=[0,2047],payload_offset_argument=[4,8],access_formula='map_base + 0x90 + masked_offset + payload_offset_argument + scan + matching_position',available_access_condition='scan + matching_position < zero_extended_u32_length',required_map_condition='0x90 + masked_offset + payload_offset_argument + scan + matching_position < 25632',case_insensitive_dereference=hex(0x16ed+shift),case_sensitive_dereference=hex(0x17bf+shift),case_insensitive_matching_position_range=[0,99],case_sensitive_matching_position_range=[0,98]))
(out/'evidence.txt').write_text('\n'.join(text)+'\n')
(out/'diagnosis.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Recorded both P-side scan boundaries; proof hashes and retained log fields checked; new loads: 0')
