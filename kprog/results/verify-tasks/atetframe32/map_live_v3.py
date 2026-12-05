from pathlib import Path
import json,re,sys,subprocess,struct,time,os
from collections import deque
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe32/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/atetframe32');S=Path('/var/tmp/kprog-tmp/atetframe32');measured=[]
for report in json.loads((R/'lifetimes.json').read_text()):
 req=report['request'][5:]
 if os.environ.get('ONLY_REQUEST') and os.environ['ONLY_REQUEST']!=req:continue
 src=S/(req+'.separate.mir')
 if not src.exists():continue
 docs=src.read_text().split('\n---\n');i=next(i for i,d in enumerate(docs) if 'body:             |' in d);head,body=docs[i].split('body:             |',1)
 selected={r['storage']:n*4 for n,r in enumerate(x for x in report['rows'] if x['scalar'] and x['width']==4)}
 scratch=max(map(int,re.findall(r'id: (\d+)',head)))+1
 declaration="  - { id: %d, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n"%scratch
 decl=re.compile(r'^  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',re.M)
 all_decl=list(decl.finditer(head));end=all_decl[-1].end();head=head[:end]+declaration+head[end:]
 head=decl.sub(lambda m:'' if int(m[1]) in selected else m[0],head)
 physical=v.machine_blocks(body);parents={n:[] for n in physical};effects={}
 for n,b in physical.items():
  uses=kills=0;effects[n]=[]
  for line in b['lines']:
   used,defined=v.register_effects(line);um=sum(1<<r for r in used);dm=sum(1<<r for r in defined);effects[n].append((um,dm));uses|=um&~kills;kills|=dm
  b['uses']=uses;b['kills']=kills
  for successor in b['successors']:parents[successor].append(n)
 livein=dict.fromkeys(physical,0);liveout=dict(livein);q=deque(physical);queued=set(q)
 while q:
  n=q.popleft();queued.remove(n);out=0
  for target in physical[n]['successors']:out|=livein[target]
  liveout[n]=out;incoming=physical[n]['uses']|(out&~physical[n]['kills'])
  if incoming!=livein[n]:
   livein[n]=incoming
   for parent in parents[n]:
    if parent not in queued:q.append(parent);queued.add(parent)
 dead_scratch={}
 for n,b in physical.items():
  live=liveout[n]
  for position in reversed(range(len(b['lines']))):
   line=b['lines'][position];um,dm=effects[n][position]
   if 'STW32 ' in line and '%stack.' in line:dead_scratch[(n,position)]=live
   live=um|(live&~dm)
 v.register_effects.cache_clear()
 rewritten=[];accesses=0;saved=0;blockn=None;position=-1
 for line in body.splitlines():
  label=re.match(r'  bb\.(\d+)[^:]*:',line)
  if label:blockn=int(label[1]);position=-1
  else:position+=1
  m=re.fullmatch(r'\s*(?:STW32 (?:killed )?\$w(\d+), %stack\.(\d+), 0|(?:dead )?\$w(\d+) = LDW32 %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?',line)
  if not m or int(m[2] or m[4]) not in selected:rewritten.append(line);continue
  accesses+=1;offset=selected[int(m[2] or m[4])]
  if m[1] is not None:
   source=int(m[1]);live=dead_scratch[(blockn,position)];free=[r for r in range(10) if r!=source and not live&(1<<r)];tmp=free[0] if free else (0 if source!=0 else 1)
   if not free:rewritten.append(f'    STD $r{tmp}, %stack.{scratch}, 0');saved+=1
   rewritten += [f'    $r{tmp} = LD_imm64 @__kprog_scalar_spills',f'    STW32 $w{source}, killed $r{tmp}, {offset}']
   if not free:rewritten.append(f'    $r{tmp} = LDD %stack.{scratch}, 0')
  else:
   dst=int(m[3]);rewritten += [f'    $r{dst} = LD_imm64 @__kprog_scalar_spills',f'    $w{dst} = LDW32 killed $r{dst}, {offset}']
 if not saved:head=head.replace(declaration,'',1)
 docs[i]=head+'body:             |'+'\n'.join(rewritten)+'\n';docs[i],reused=v.reuse_frame_storage(docs[i]);docs[0]=docs[0].replace('  @__a64_stack =',f'  @__kprog_scalar_spills = internal global [{len(selected)} x i32] zeroinitializer, section ".bss.kprog_stack", align 8\n  @__a64_stack =',1)
 inp=S/(req+'.map-v3.mir');inp.write_text(v.compact_mir_debug('\n---\n'.join(docs)));obj=R/(req+'.map-v3.bpf.o')
 row=dict(request=report['request'],scalar32_components=len(selected),rewritten_accesses=accesses,scratch_saves=saved,reused=len(reused),B=str(obj))
 with (R/(req+'.map-v3.llc.log')).open('w') as log:
  p=subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(inp),'-o',str(obj)],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 row['exit_status']=p.returncode
 if not p.returncode:
  with obj.open('rb') as f:ins=list(struct.iter_unpack('<BBhi',ELFFile(f).get_section_by_name('kprobe/trusted').data()))
  row.update(frame_bytes=max([-o for c,r,o,m in ins if c&7==1 and r>>4==10 or c&7 in (2,3) and r&15==10]+[0]),instructions=len(ins))
  comp=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(R/(req+'.bpf.o')),str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True);row['comparison']=comp.stdout.strip()
 measured.append(row);(R/'map-v3-measurements.json').write_text(json.dumps(measured,indent=2)+'\n');print(req,'mapped',len(selected),'exit',p.returncode,'frame',row.get('frame_bytes'),flush=True)
(R/'map-v3-measure.rc').write_text('0\n')
