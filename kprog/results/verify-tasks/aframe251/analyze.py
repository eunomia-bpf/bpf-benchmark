import bisect,collections,gzip,hashlib,itertools,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe251'); OLD=Path('/workspaces/kprog-raw/aframe249')
B=Path('/workspaces/kprog-raw/aframe246/gen/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/trusted_arm64.bpf.o')
with B.open('rb') as f: data=ELFFile(f).get_section_by_name('kprobe/trusted').data()
ins={n//8:struct.unpack('<BBhi',data[n:n+8]) for n in range(0,len(data),8)}
asm={int(m[1]):m[2] for l in (R/'B-disassembly.txt').read_text().splitlines() if (m:=re.match(r'\s*(\d+):\s+(?:[0-9a-f]{2} ){7}[0-9a-f]{2}\s+(.*)',l))}
rows=json.loads(Path('/workspaces/kprog-raw/aframe246/diagnostic-aframe248/btf-map.json').read_text())['sections']['kprobe/trusted']; indexes=[x['B'] for x in rows]
src=Path('/var/tmp/kprog-tmp/aframe248/post-HZ4h1r.c').read_text().splitlines()
def annotation(n):
 r=rows[bisect.bisect_right(indexes,n)-1];line=r['line'];native=next((s.strip() for s in reversed(src[:line]) if re.match(r'arm64_l_[0-9a-f]+:',s)),None) if r['file'].endswith('.c') else None
 return dict(B=n,instruction=asm.get(n,''),line=line,text=r['text'],native_label=native)
def edges(n):
 op,rs,off,imm=ins[n];cls=op&7
 if cls in (5,6):
  j=op&0xf0
  if j==0x90:return []
  if j==0:return [n+1+(imm if cls==6 else off)]
  if j!=0x80:return [n+1,n+1+off]
 return [n+(2 if op==0x18 else 1)]
succ={n:[x for x in edges(n) if x in ins] for n in ins if n==0 or ins[n-1][0]!=0x18}
assert all(e in succ for es in succ.values() for e in es), 'CFG target is not an instruction boundary'
pred=collections.defaultdict(list)
for n,es in succ.items():
 for e in es:pred[e].append(n)
def access(n,slot):
 op,rs,off,imm=ins[n];cls=op&7;size={0:4,8:2,16:1,24:8}[op&24];regs=rs&15,rs>>4
 if cls not in (1,2,3) or (op&0xe0)!=0x60:return None,0
 if (cls==1 and regs[1]!=10) or (cls in (2,3) and regs[0]!=10):return None,0
 mask=sum(1<<i for i in range(8) if off<=-slot+i<off+size)
 return ('read' if cls==1 else 'write'),mask

def frontier(slot,reverse=False):
 # Each state tracks bytes still belonging to the value present at B22635.
 todo=collections.deque([(22635,255)] if not reverse else [(n,255) for n in pred[22635]]);seen=set();hits={};exits=0
 while todo:
  n,mask=todo.popleft()
  if (n,mask) in seen:continue
  seen.add((n,mask));kind,part=access(n,slot);part &= mask
  if part and (kind=='write' if reverse else kind=='read'):
   hits[n]=hits.get(n,0)|part
   if not reverse:continue
  if kind=='write':mask &= ~part
  if not mask:continue
  es=pred[n] if reverse else succ.get(n,[])
  if not es:exits+=1
  todo.extend((e,mask) for e in es)
 return dict(hits=[dict(**annotation(n),byte_mask=m) for n,m in sorted(hits.items())],states=len(seen),boundary_paths=exits)
def fields(s):return {m[1]:m[2].strip() for m in re.finditer(r'(R\d+|fp-\d+)=(.*?)(?=\s(?:R\d+|fp-\d+)=| refs=|$)',s)}
groups=json.loads((OLD/'terminal-parent-groups.json').read_text())['parent_groups'];states=[fields(g['state']) for g in groups]
keys=sorted(set().union(*states));vary=[k for k in keys if len({s.get(k,'ABSENT') for s in states})>1]
partitions={k:[dict(value=v,groups=[i for i,s in enumerate(states) if s.get(k,'ABSENT')==v]) for v in sorted({s.get(k,'ABSENT') for s in states})] for k in vary}
minimal=[]
for count in range(1,len(vary)+1):
 minimal=[list(ks) for ks in itertools.combinations(vary,count) if len({tuple(s.get(k,'ABSENT') for k in ks) for s in states})==len(states)]
 if minimal:break
slots=[int(k[3:]) for k in vary if k.startswith('fp-')]
report=dict(source_commit='de4b93ea1dbcb2986d3dead2c35a4d319871351e',B=str(B),B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),terminal_return=22635,parent_shapes=len(states),varying_fields=vary,partitions=partitions,minimal_distinguishing_field_sets=minimal,slots={str(s):dict(forward=frontier(s),backward=frontier(s,True)) for s in slots},method='Exact executable CFG, direct R10-relative byte reads/writes only; forward first reads prove a slot live on a path. Absence of direct reads does not prove dead with aliased accesses. Backward returns reaching writes, without a dominance claim.')
(R/'slot-liveness.json').write_text(json.dumps(report,indent=2)+'\n')
print('parent shapes',len(states),'varying fields',len(vary),'minimal distinguishing sets',len(minimal),'size',len(minimal[0]))
for s,v in report['slots'].items():print('fp-'+s,'first reads',[(x['B'],x['native_label']) for x in v['forward']['hits']][:6],'reaching writes',[x['B'] for x in v['backward']['hits']][:8])

remaining=[k for k in vary if k not in {'fp-424','fp-440'}]
assert len({tuple(s.get(k,'ABSENT') for k in remaining) for s in states})==15
assert 22527 not in {h['B'] for h in report['slots']['408']['backward']['hits']}
assert report['slots']['408']['forward']['hits'][0]['B']==22985
assert report['slots']['416']['forward']['hits'][0]['B']==22927
assert len(minimal[0])==4 and len(minimal)==36
checks={'CFG_edges_target_instruction_starts':True,'parent_groups':len(states),'minimum_distinguishing_fields':len(minimal[0]),'minimal_field_sets':len(minimal),'shapes_after_removing_no_direct_read_slots':15,'B22527_not_a_reaching_definition_of_fp408_at_B22635':True,'source_records':len(rows),'matching_source_records':sum(r['file'].endswith('.c') and 0<r['line']<=len(src) and src[r['line']-1]==r['text'] for r in rows)}
(R/'analysis-checks.json').write_text(json.dumps(checks,indent=2)+'\n')

positive=[r for r in rows if r['file'].endswith('.c') and r['line']>0]
assert all(r['line']<=len(src) and src[r['line']-1]==r['text'] for r in positive)
checks['generated_C_positive_line_records']=len(positive)
checks['generated_C_records_without_source_line']=sum(r['file'].endswith('.c') and r['line']==0 for r in rows)
checks['all_positive_generated_C_records_match']=True
(R/'analysis-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
