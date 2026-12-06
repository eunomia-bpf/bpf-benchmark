from pathlib import Path
from collections import deque
import json,re,sys,inspect
r=Path('/workspaces/kprog-raw/xlsframe59');s=Path('/var/tmp/kprog-tmp/xlsframe59')
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe59/kprog')
import verifier_shaping as v
original_effects=v.register_effects
def instruction_effects(line):
 if line.strip().startswith(('liveins:', 'successors:', 'DBG_')):return set(),set()
 return original_effects(line)
instruction_effects.cache_clear=original_effects.cache_clear
v.register_effects=instruction_effects
reports=json.loads((r/'lifetimes-ext.json').read_text());text=(s/'LSEu4v.separate-ext.mir').read_text();docs=text.split('\n---\n');di=next(i for i,d in enumerate(docs) if 'body:             |' in d);head,body=docs[di].split('body:             |',1);lines=body.splitlines()
load=re.compile(r'\s*(?:dead )?\$([rw])(\d+) = (?:LDD|LDW32) %stack\.(\d+), 0');protected=set()
for i,line in enumerate(lines):
 m=load.match(line)
 if not m:continue
 tracked={m[2]}
 for following in lines[i+1:i+16]:
  if re.match(r'  bb\.',following):break
  if following.strip().startswith(('DBG_',';')):continue
  mask=re.match(r'\s*\$w\d+ = AND_ri_32 (?:killed )?\$w(\d+), 255(?:,|$)',following)
  if mask and mask[1] in tracked:protected.add(int(m[3]));break
  copy=re.match(r'\s*(?:dead )?\$[rw](\d+) = (?:COPY|MOV_rr) (?:killed )?\$[rw](\d+)',following)
  defined=re.match(r'\s*(?:dead )?\$[rw](\d+) =',following)
  if copy and copy[2] in tracked:tracked.add(copy[1])
  elif defined:tracked.discard(defined[1])
  if not tracked or re.search(r'\b(?:JMP|JAL|CALL)\b',following):break
selected={row['storage'] for report in reports for row in report['rows'] if row['scalar'] and row['storage'] in protected and row['width']==4}
blocks=v.machine_blocks(body);parents={n:[] for n in blocks};effects={}
for n,b in blocks.items():
 es=[]
 for line in b['lines']:
  used,defined=v.register_effects(line);um=sum(1<<x for x in used);dm=sum(1<<x for x in defined)
  copy=re.match(r'\s*(?:dead )?\$[rw](\d+) = (?:COPY|MOV_rr(?:_32)?) (?:killed )?\$[rw](\d+)',line)
  mask=re.match(r'\s*(?:dead )?\$w\d+ = AND_ri_32 (?:killed )?\$w\d+, (\d+)(?:,|$)',line)
  mode='copy' if copy else 'mask' if mask and int(mask[1])<=255 else 'normal'
  es.append((um,dm,mode,int(copy[1]) if copy else None,int(copy[2]) if copy else None))
 effects[n]=es
 for target in b['successors']:parents[target].append(n)
def transfer(es,out):
 for um,dm,mode,dst,src in reversed(es):
  need=(um if mode=='normal' else ((1<<src) if out&(1<<dst) else 0) if mode=='copy' else 0)
  out=(out&~dm)|need
 return out
before=dict.fromkeys(blocks,0);q=deque(blocks);queued=set(q)
while q:
 n=q.popleft();queued.remove(n);out=0
 for target in blocks[n]['successors']:out|=before[target]
 incoming=transfer(effects[n],out)
 if incoming!=before[n]:
  before[n]=incoming
  for p in parents[n]:
   if p not in queued:q.append(p);queued.add(p)
safe_reads=set();tags={};tag_reads={};nextslot=max(map(int,re.findall(r'id: (\d+)',head)))+1
for n,b in blocks.items():
 out=0
 for target in b['successors']:out|=before[target]
 for pos in reversed(range(len(b['lines']))):
  line=b['lines'][pos];e=effects[n][pos];m=load.match(line)
  if m and int(m[3]) in selected and not out&(1<<int(m[2])):
   slot=int(m[3]);safe_reads.add((n,pos));tag_reads[slot]=tag_reads.get(slot,0)+1
  out=transfer([e],out)
for slot in sorted(tag_reads):tags[slot]=nextslot;nextslot+=1
target_slot=next(row['storage'] for report in reports for row in report['rows'] if row['storage']==1382)
assert tag_reads[target_slot]==496
assert sum(1 for line in lines if re.match(r'\s*STW32 (?:killed )?\$w\d+, %stack\.'+str(target_slot)+r', 0',line))==24
shadow=nextslot;nextslot+=1;tags[-1]=shadow
shadow_defs=[];shadow_uses=0;register4_uses=0
split_uses=0
split_block=max(blocks)+1
clone=['  bb.'+str(split_block)+':']
for source_line in blocks[30098]['lines']:
 if re.match(r'\s*\$w1 = COPY \$w6,',source_line):
  source_line='    $w1 = LDB32 %stack.'+str(tags[target_slot])+', 0'
  split_uses+=1
 clone.append(source_line)
newlines=[];n=None;pos=-1;stores=0
store=re.compile(r'\s*STW32 (?:killed )?\$w(\d+), %stack\.(\d+), 0')
for line in lines:
 label=re.match(r'  bb\.(\d+)[^:]*:',line)
 if label:n=int(label[1]);pos=-1
 else:pos+=1
 m=load.match(line)
 if m and (n,pos) in safe_reads:
  line=re.sub(r'\$[rw](\d+) = (?:LDD|LDW32) %stack\.\d+, 0',lambda k:'$w'+k[1]+' = LDB32 %stack.'+str(tags[int(m[3])])+', 0',line)
 if n==30097 and line.strip().startswith('successors:'):line=line.replace('%bb.30098','%bb.'+str(split_block))
 if n==30109 and re.match(r'\s*\$w4 = AND_ri_32 (?:killed )?\$w4, 255',line):
  newlines.append('    $w4 = LDB32 %stack.'+str(tags[1776])+', 0');register4_uses+=1
 if n==30107 and re.match(r'\s*\$w1 = COPY \$w6,',line):
  line='    $w1 = LDB32 %stack.'+str(shadow)+', 0';shadow_uses+=1
 newlines.append(line)
 if n in [30094,30096,30103] and re.match(r'\s*\$w6 = (?:COPY|MOV_ri_32)',line):
  newlines[-1]=newlines[-1].replace('killed ','')
  newlines.append('    STB32 $w6, %stack.'+str(shadow)+', 0');shadow_defs.append(n)
 if n==30097 and re.match(r'\s*\$w6 = LDW32 %stack\.1382, 0',line):
  newlines.extend(['    $w1 = LDB32 %stack.'+str(tags[target_slot])+', 0','    STB32 $w1, %stack.'+str(shadow)+', 0']);shadow_defs.append(n)
 if n==30097 and re.match(r'\s*\$w6 = LDW32 %stack\.1382, 0',line):newlines.append('    JMP %bb.'+str(split_block))
 m=store.match(line)
 if m and int(m[2]) in tags:
  # Keep both values; the original full-word spill is subsequently map-backed.
  newlines[-1]=newlines[-1].replace('killed ','')
  newlines.append('    STB32 $w'+m[1]+', %stack.'+str(tags[int(m[2])])+', 0');stores+=1
assert register4_uses==1
(r/'register4-shadow.json').write_text(json.dumps(dict(full_storage=1776,byte_storage=tags[1776],use_block=30109,uses=register4_uses,preserved_register=4),indent=2)+'\n')
assert split_uses==1
assert sorted(shadow_defs)==[30094,30096,30097,30103] and shadow_uses==1
(r/'merged-shadow.json').write_text(json.dumps(dict(shadow_slot=shadow,definitions=shadow_defs,use_block=30107,uses=shadow_uses,temporary=1,temporary_overwritten_in_successor=split_block,component_byte=tags[target_slot]),indent=2)+'\n')
end=next((i for i,l in enumerate(newlines) if l.strip()=='...'),len(newlines))
newlines[end:end]=['']+clone
(r/'split-use.json').write_text(json.dumps(dict(component=1382,storage=target_slot,byte_storage=tags[target_slot],block=split_block,original_block=30098,split_predecessor=30097,split_uses=split_uses,stores=24,preserved_register=6),indent=2)+'\n')
# Each byte is private and has the same reaching stores as its full scalar word.
decl=re.compile(r'^  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',re.M)
last=list(decl.finditer(head))[-1].end();extra=''
for slot in tags.values():
 extra+="  - { id: %d, name: '', type: spill-slot, offset: 0, size: 1, alignment: 1,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n"%slot
head=head[:last]+extra+head[last:]
docs[di]=head+'body:             |'+'\n'.join(newlines)+'\n';(s/'LSEu4v.separate-ext.mir').write_text('\n---\n'.join(docs))
(r/'byte-tags.json').write_text(json.dumps(dict(tags=tags,reads=len(safe_reads),stores=stores,reads_per_cell=tag_reads),indent=2)+'\n')
# Color byte cells independently; retain full-width pointer and scalar histories.
code=inspect.getsource(v.reuse_frame_storage).replace('def reuse_frame_storage(', 'def reuse_bytes(').replace('size: [48], alignment: [48]','size: 1, alignment: 1').replace('(?:STD|STW32)','(?:STB32)').replace('(?:STD_imm|STW_imm)','(?:STB_imm)').replace('(?:LDD|LDW32)','(?:LDB32)').replace(' else 4)',' else 1)').replace('sizes[slot]==4','sizes[slot]==1')
ns=dict(v.__dict__);exec(code,ns);reuse_bytes=ns['reuse_bytes']
original=v.reuse_frame_storage
byte_changes=[]
def reuse_all(document):
 document,changes=reuse_bytes(document);byte_changes.extend(changes)
 return original(document)
v.reuse_frame_storage=reuse_all
print('tag cells',len(tags),'local byte reads',len(safe_reads),flush=True)
exec(compile((r/'map.py').read_text(),str(r/'map.py'),'exec'))
(r/'byte-reuse.json').write_text(json.dumps(byte_changes,indent=2)+'\n')
