from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,gzip,re,collections
R=Path('/workspaces/kprog-raw/agenerr135');old=json.load(open('/workspaces/kprog-raw/agenerr134/loop-evidence.json'))
with open(old['B'],'rb') as f:code=ELFFile(f).get_section_by_name('kprobe/trusted').data()
ins=[struct.unpack_from('<BBhi',code,i) for i in range(0,len(code),8)];N=len(ins)
uses=[];defs=[];succ=[]
for i,(op,regs,off,imm) in enumerate(ins):
 cls=op&7;dst=regs&15;src=regs>>4;kind=op&0xf0;u=d=0
 if cls in (4,7):
  d=1<<dst
  if kind!=0xb0:u|=1<<dst
  if op&8:u|=1<<src
 elif cls==1:
  u=1<<src;d=1<<dst
  if src==10:
   width={0:4,8:2,16:1,24:8}[op&24]
   for at in range(off,off+width):
    if -512<=at<0:u|=1<<(11+at+512)
 elif cls in (2,3):
  u=1<<dst
  if cls==3:u|=1<<src
  if dst==10:
   width={0:4,8:2,16:1,24:8}[op&24]
   for at in range(off,off+width):
    if -512<=at<0:d|=1<<(11+at+512)
 elif cls in (5,6):
  if kind==0x80:u=sum(1<<r for r in range(1,6));d=sum(1<<r for r in range(6))
  elif kind==0x90:u=1
  elif kind!=0:
   u=1<<dst
   if op&8:u|=1<<src
 elif op==0x18:d=1<<dst
 if op==0x18:ss=[i+2]
 elif cls in (5,6) and kind==0x90:ss=[]
 elif cls in (5,6) and kind==0:ss=[i+1+(imm if op==6 else off)]
 elif cls in (5,6) and kind!=0x80:ss=[i+1,i+1+off]
 else:ss=[i+1]
 uses.append(u);defs.append(d);succ.append([s for s in ss if 0<=s<N])
live=[0]*N
for iteration in range(200):
 changed=False
 for i in range(N-1,-1,-1):
  out=0
  for j in succ[i]:out|=live[j]
  val=uses[i]|(out&~defs[i])
  if val!=live[i]:live[i]=val;changed=True
 if not changed:break
else:raise RuntimeError('liveness convergence')
slots=sorted({((bit-11-512)//8)*8 for bit in range(11,523) if live[27150]>>bit&1})
heads={27141,27148,27150};observed={h:collections.defaultdict(set) for h in heads};pat=re.compile(r'^(\d+): \(');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(old['capture'],'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in heads or ';' not in line:continue
  head=int(m[1]);state=line.split(';',1)[1];ts=list(tok.finditer(state))
  for j,t in enumerate(ts):
   val=state[t.end():ts[j+1].start() if j+1<len(ts) else len(state)].strip()
   val=re.sub(r'\b(?:id|ref_id|ref_obj_id)=\d+',lambda m:m[0].split('=')[0]+'=<identifier>',val)
   observed[head][t[1]].add(val)
report=dict(source_commit=old['source_commit'],B_sha256=old['B_sha256'],regions=old['loops'][:3],leading_loop_live_registers=[r for r in range(11) if live[27150]>>r&1],leading_loop_live_direct_stack_words=slots,leading_loop_observed_states={str(h):{k:sorted(v)[:32] for k,v in d.items()} for h,d in observed.items()},liveness_method='Backward bit liveness for registers and direct R10-relative bytes. Indirect memory uses retain address registers. Capture state lines are deltas; omitted values have no reconstructed value here.',measured_cause='At B27150/P0x2d74 a constant destination index 80 and length 64 traverse tag slots 10..17 with byte-lane offsets 0,8,16,24,32,40,48,56. Fixed-range lowering can emit the same eight logical scalar-tag writes directly.')

# Reconstruct delta state only while each component remains observed; a definition
# without a printed replacement loses the component rather than guessing its value.
current={};live_values=collections.defaultdict(set);head_samples=0
branch=re.compile(r'^from (\d+) to (\d+):\s*(.*)')
def parse_state(state):
 ts=list(tok.finditer(state));out={}
 for j,t in enumerate(ts):
  key=t[1].removesuffix('_w');val=state[t.end():ts[j+1].start() if j+1<len(ts) else len(state)].strip()
  val=re.sub(r'\b(?:id|ref_id|ref_obj_id)=\d+',lambda m:m[0].split('=')[0]+'=<identifier>',val)
  out[key]=val
 return out
with gzip.open(old['capture'],'rt',errors='replace') as f:
 for line in f:
  b=branch.match(line)
  if b:current=parse_state(b[3]);continue
  hit=pat.match(line)
  if not hit:continue
  i=int(hit[1])
  if i>=N:continue
  for bit in range(11):
   if defs[i]>>bit&1:current.pop('R'+str(bit),None)
  op,regs,off,imm=ins[i]
  if op&7 in (2,3) and regs&15==10:current.pop('fp'+str((off//8)*8),None)
  if ';' in line:current.update(parse_state(line.split(';',1)[1]))
  if i==27150:
   head_samples+=1
   for key,val in current.items():
    if key in ('R2','R5','R10') or (key.startswith('fp-') and key[2:].lstrip('-').isdigit() and int(key[2:]) in slots):live_values[key].add(val)
report['leading_loop_live_observed_differences']={k:sorted(v)[:32] for k,v in live_values.items() if len(v)>1}
report['leading_loop_live_observed_invariants']={k:next(iter(v)) for k,v in live_values.items() if len(v)==1}
report['leading_loop_delta_head_samples']=head_samples
report['leading_loop_pointer_offsets']='No differing live pointer register is observed at B27150; R10 is the fixed frame base. Stack pointer-value differences are recorded where present in reconstructed deltas.'

(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['leading_loop_live_registers','leading_loop_live_direct_stack_words','measured_cause']}))
