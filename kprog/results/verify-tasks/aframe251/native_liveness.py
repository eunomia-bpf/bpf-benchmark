import collections,importlib.util,json,re,sys,os
from pathlib import Path
W=Path(os.environ.get('KPROG_WORKTREE','/workspaces/repository'))
spec=importlib.util.spec_from_file_location('ts',W/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
body=ts.gen.parse_flat_instructions(Path('/workspaces/kprog-raw/aframe251/P-disassembly.txt').read_text())
by={i.addr:i for i in body};following={i.addr:j.addr for i,j in zip(body,body[1:])};effects={};successors={}
def regs(s):return {int(n) for n in re.findall(r'\b[xw](\d+)\b',s)}
defining=set('sub mov adrp adr add ldr ldrb ldrh ldrsb ldrsh ldrsw lsr asr lsl orr ands and cinv orn neg eor mvn ubfx sbfx ubfiz subs adds csel cset'.split())
for i in body:
 op=i.mnemonic;args=', '.join(i.operands);used=regs(args);defined=set();es=[following[i.addr]] if i.addr in following else []
 if op=='ret':used=set(range(31));es=[]
 elif op=='bl':used=set(range(31)) # conservative across calls
 elif op in defining:defined=regs(i.operands[0]);used=regs(', '.join(i.operands[1:]))
 elif op=='ldp':defined=regs(', '.join(i.operands[:2]));used=regs(', '.join(i.operands[2:]))
 if '[' in args and (']!' in args or '],' in args):
  base=regs(args[args.index('['):].split(',')[0]);used|=base;defined|=base
 if op=='b' or op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
  target=ts.gen.branch_target(i.operands[-1]);es=([target] if target in by else [])+([] if op=='b' else es)
 effects[i.addr]=(used,defined);successors[i.addr]=es
live={a:set() for a in by}
changed=True
while changed:
 changed=False
 for i in reversed(body):
  used,defined=effects[i.addr];v=used|(set().union(*(live[a] for a in successors[i.addr]))-defined)
  if v!=live[i.addr]:live[i.addr]=v;changed=True
report={'P_entry':'0x3cc4','live_gprs':sorted(live[0x3cc4]),'dead_gprs':sorted(set(range(30))-live[0x3cc4]),'method':'Native instruction effects as in arm64_dead_join_registers, conservative all-GPR uses at calls and return. Reads precede writes on read/modify/write operations. Native memory contents and flags are not declared dead by this analysis.','first_uses':{}}
for reg in [9,10,11,12,13,14,15,16,17,18,25,27]:
 todo=collections.deque([(0x3cc4,[])]);seen=set();hits=[]
 while todo:
  a,path=todo.popleft()
  if a in seen:continue
  seen.add(a);used,defined=effects[a]
  if reg in used:
   i=by[a];hits.append({'P':hex(a),'instruction':i.mnemonic+' '+', '.join(i.operands),'path':[hex(v) for v in path+[a]]});continue
  if reg not in defined:todo.extend((t,path+[a]) for t in successors[a])
 report['first_uses']['X'+str(reg)]=hits
Path('/workspaces/kprog-raw/aframe251/native-liveness.json').write_text(json.dumps(report,indent=2)+'\n')
print('live',report['live_gprs'],'dead',report['dead_gprs'])
for k in ['X9','X10','X11','X12','X27']:print(k,[(x['P'],x['instruction']) for x in report['first_uses'][k]])
# Must equality over native bits, modulo 2**64. All register writes and calls
# invalidate the relation unless the instruction explicitly establishes it.
pred=collections.defaultdict(list)
for a,es in successors.items():
 for e in es:pred[e].append(a)
entry=body[0].addr
before={a:a!=entry for a in by};after=dict(before)
def transfer(a,v):
 i=by[a];args=[re.sub(r'#0x10\b','#16',x) for x in i.operands]
 if i.mnemonic=='add' and args==['x10','x9','#16']:return True
 if i.mnemonic=='sub' and args==['x9','x10','#16']:return True
 if i.mnemonic in {'bl','blr'} or ({9,10}&effects[a][1]):return False
 readonly={'cmp','cmn','tst','b','ret','cbz','cbnz','tbz','tbnz','str','strb','strh','stur','sturb','sturh','stp','nop'}
 if i.mnemonic not in defining|{'ldp'}|readonly and not i.mnemonic.startswith('b.') and ({9,10}&regs(', '.join(i.operands))):return False
 return v
changed=True;rounds=0
while changed:
 changed=False;rounds+=1
 for i in body:
  a=i.addr;v=False if a==entry or not pred[a] else all(after[p] for p in pred[a]);out=transfer(a,v)
  if (before[a],after[a])!=(v,out):before[a],after[a]=v,out;changed=True
proof={'relation':'X10 == (X9 + 16) modulo 2**64','true_at_loop_entry':before[0x3cc4],'rounds':rounds,'native_instruction_count':len(body),'establishing_instructions':[dict(P=hex(a),instruction=by[a].mnemonic+' '+', '.join(by[a].operands)) for a in by if transfer(a,False)],'method':'Conservative forward must analysis; conjunction across all CFG predecessors; entry false; unknown register writes and every BL/BLR invalidate; ADD X10,X9,#16 and SUB X9,X10,#16 establish the bit equality. The equality does not establish matching pointer tags or widths.'}
assert proof['true_at_loop_entry']
Path('/workspaces/kprog-raw/aframe251/native-equality.json').write_text(json.dumps(proof,indent=2)+'\n')
print('native bit equality at 0x3cc4',proof['true_at_loop_entry'],'fixed-point rounds',rounds)

reaching={}
for reg in [9,10,27]:
 q=collections.deque(pred[0x3cc4]);seen=set();hits=[]
 while q:
  a=q.popleft()
  if a in seen:continue
  seen.add(a)
  if reg in effects[a][1]:
   i=by[a];hits.append(dict(P=hex(a),instruction=i.mnemonic+' '+', '.join(i.operands)));continue
  q.extend(pred[a])
 reaching['X'+str(reg)]=hits
Path('/workspaces/kprog-raw/aframe251/native-reaching-definitions.json').write_text(json.dumps(reaching,indent=2)+'\n')
