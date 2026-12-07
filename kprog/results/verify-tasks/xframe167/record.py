from pathlib import Path
import bisect, gzip, hashlib, json, re, struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe167');P=Path('/workspaces/kprog-raw/xframe166')
load=json.loads((P/'load.json').read_text());btf=json.loads((P/'btf.json').read_text());keys=[r['B'] for r in btf]
log=next((P/'verdicts').glob('*.log.gz'));lines=gzip.open(log,'rt').read().splitlines()
bs=[48648,48654,48665,48666,48670,48671,48818,48821,48822,48823,48824,48825,48826,48827,48829,48830,48831,48832,48834,48673,48674,48675,48676,48677,48678,48679,48681,48682,48683]
selected={}
for line in lines:
 m=re.match(r'^(\d+): \([0-9a-f]{2}\) (.*)',line)
 if not m or int(m[1]) not in bs:continue
 b=int(m[1]);instruction=m[2].split(';')[0].split(' R0=')[0].strip()
 vals={}
 annotations=line.split(';',1)[1] if ';' in line else line
 for q in re.finditer(r'(R\d+|fp-\d+)=([^\n]+?)(?= (?:R\d+|fp-\d+|refs)=|$)',annotations):
  if q[1] in ('R0','R1','R2','R3','R9','fp-312'):vals[q[1]]=q[2].strip()
 source=btf[bisect.bisect_right(keys,b)-1]
 selected[b]=dict(B=b,instruction=instruction,values=vals,source={k:source[k] for k in ('B','line','text')})
obj=next((P/'gen').glob('*/trusted_x86.bpf.o'))
with obj.open('rb') as f:
 elf=ELFFile(f);code=elf.get_section_by_name('kprobe/trusted').data()
 branch=[]
 for b in range(49437,49449):
  op,regs,off,imm=struct.unpack_from('<BBhi',code,b*8);branch.append(dict(B=b,opcode=hex(op),dst=regs&15,src=regs>>4,offset=off,immediate=imm))
terminal=next(x for x in reversed(lines) if x.startswith('processed '))
old=json.loads(Path('/workspaces/kprog-raw/xframe165/summary.json').read_text())
report=dict(request=load['request'],generating_commit=load['generating_commit'],verify_source_commit=load['verify_source_commit'],object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),log=str(log),verdict=load['status'],processed=87992,first_refusal_B=48683,reason='R2 unbounded memory access, make sure to bounds check any such access',frame_bytes=448,rounded_chain_bytes=448,instruction_slots=load['instruction_slots'],terminal=terminal,instructions=[selected[b] for b in bs if b in selected],stack_SP_branch=dict(native_address='0x1577',source_line=5947,B=49443,instructions=branch,mapping='Sixth equal native stack-SP BTF annotation, matching the predecessor ordinal.',visits=None,visit_status='No full-state diagnostic or visit counters were generated for this non-processing-limit refusal.'),prior_measurements=[dict(commit=old['before_commit'],head_B=543,header_visits=5,body_visits=16687008,branch_line=5797,branch_visits=2417010,entries=[dict(B=329160,visits=142282),dict(B=329161,visits=142282)],rounded_chain_bytes=480),dict(commit=old['after_commit'],head_B=573,header_visits=5,body_visits=16688448,branch_line=5871,branch_visits=1695408,entries=[dict(B=331592,visits=168452),dict(B=331593,visits=168452)],rounded_chain_bytes=448)],new_checker_loads_this_session=0,new_generation_this_session=0,production_landed=False,jobs_running=[])
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k not in ('instructions','stack_SP_branch','prior_measurements')}
summary['counts']={'Tetragon':{'named_before':'0/33','named_after':'0/33','application_before':'68/116','application_after':'68/116'},'Tracee':{'named_before':'0/19','named_after':'0/19','application_before':'132/165','application_after':'132/165'}}
summary['counts_source']='Supplied task snapshot; no new census.'
(R/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Recorded',len(selected),'instruction positions; B48683 refused; processed 87992; chain 448 B.')
for b in (48827,48829,48675,48682):
 x=selected[b];print('B'+str(b),x['instruction'],str(x['values'])[:230])
