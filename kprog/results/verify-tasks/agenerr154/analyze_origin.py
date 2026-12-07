from pathlib import Path
import subprocess,re,json,gzip
ROOT=Path('/workspaces/kprog-raw/agenerr152')
OUT=Path('/workspaces/kprog-raw/agenerr154')
request='arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'
obj=ROOT/'candidate'/request/'trusted_arm64.proof.o'
log=ROOT/'results/agenerr152-000'/(request+'.log.gz')
source=Path('/var/tmp/kprog-tmp/agenerr152/candidate.c').read_text().splitlines()
def dump(*args):
 return subprocess.check_output(['llvm-objdump-18',*args],stdin=subprocess.DEVNULL,text=True)
ins={int(m[1],16):m[2] for line in dump('-d','--no-show-raw-insn',str(obj)).splitlines() if (m:=re.match(r'\s*([0-9a-f]+):\s*(.*)',line))}
pred={pc:[] for pc in ins}
for pc,text in ins.items():
 op=text.split()[0];targets=[]
 if op in ('b','cbz','cbnz','tbz','tbnz') or op.startswith('b.'):
  match=re.search(r'0x([0-9a-f]+)\s*<',text)
  if match:targets.append(int(match[1],16))
 if op not in ('b','ret','br'):targets.append(pc+4)
 for target in targets:
  if target in pred:pred[target].append(pc)
def writes(text,reg):
 op,*rest=text.split(None,1)
 args=rest[0].split(',') if rest else []
 names=(reg,reg.replace('x','w',1))
 if op=='ldp':return any(a.strip() in names for a in args[:2])
 if op in ('bl','blr'):return int(reg[1:])<=18
 if op in ('str','strb','strh','stur','stp','cmp','cmn','tst','b','cbz','cbnz','tbz','tbnz','ret','br') or op.startswith('b.'):return False
 return bool(args) and args[0].strip() in names
def definitions(pc,reg):
 todo=pred[pc][:];seen=set();found=[]
 while todo:
  current=todo.pop()
  if current in seen:continue
  seen.add(current)
  if writes(ins[current],reg):found.append(current)
  else:todo.extend(pred[current])
 return {hex(pc):ins[pc] for pc in sorted(found)}
log_lines=gzip.open(log,'rt',errors='replace').read().splitlines()
wanted={21291,21294,21296,21305,21312,21313,22524,22525,22577,22578,24192,30774,30775,30776,30777,30785,30786}
trace=[]
for line in log_lines:
 m=re.match(r'(\d+):',line)
 if m and int(m[1]) in wanted:
  trace.append(dict(B=int(m[1]),instruction=line.split(';')[0].strip(),state=line.split(';',1)[1].strip() if ';' in line else ''))
locations={};location=''
bobj=ROOT/'candidate'/request/'trusted_arm64.bpf.o'
for line in dump('-d','-l','--no-show-raw-insn',str(bobj)).splitlines():
 if line.startswith('; /'):location=line
 m=re.match(r'\s*(\d+):',line)
 if m and int(m[1]) in wanted:
  ln=re.search(r'\.c:(\d+)',location)
  if ln:
   n=int(ln[1]);comments=[s.strip() for s in source[max(0,n-15):n] if '/*' in s]
   locations[m[1]]=dict(C_line=n,native_comment=comments[-1] if comments else '',debug_location=location)
origin=definitions(0x4c6c,'x10')
assert '0x4c10' not in origin
assert definitions(0x4c10,'x14')=={'0x4c00':ins[0x4c00]}
evidence=dict(request='post-xKDiTz',B_source_commit='4677df2bddb44b521aff41723d21b6a4504c06e2',B_object=str(bobj),native_object=str(obj),retained_log=str(log),verdict='refused',processed=29759,first_refusal_B=30786,frame_bytes=312,x10_reaching_definitions_at_4c6c=origin,x9_reaching_definitions_at_4bc4=definitions(0x4bc4,'x9'),x14_reaching_definitions_at_4c10=definitions(0x4c10,'x14'),x10_reaching_definitions_at_4c00=definitions(0x4c00,'x10'),native_local={hex(pc):text for pc,text in ins.items() if 0x4bb0<=pc<=0x4bdc or 0x4bf0<=pc<=0x4c1c},trace=trace,B_locations=locations,interpretation='P0x4c10 is confined to the byte-copy loop; it does not define x10 at P0x4c6c. A tag read as zero at B21291 is stored with u32 width at B21294, and read as an unconstrained u32 at B21312. Later stores carry this unknown tag to fp-56 and fp-28. The pointer payload at fp-96 is scalar on the recorded path. No source pointer type is inferred from its sign bit.')
(OUT/'origin-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(dict(reaching_definitions=len(origin),copy_loop_reaches_load=False,tag_zero_before_B=21294,tag_unknown_at_B=21312,refusal_B=30786)))
