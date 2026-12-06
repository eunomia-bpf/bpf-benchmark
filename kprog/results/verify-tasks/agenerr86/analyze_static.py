from pathlib import Path
import re,json,hashlib
R=Path('/workspaces/kprog-raw/agenerr86')
ins={}
for line in (R/'native.txt').read_text().splitlines():
 m=re.match(r'^\s*([0-9a-f]+):\s+([a-z][a-z0-9.]*)\s*(.*)',line)
 if m and not m[2].startswith('R_'):ins[int(m[1],16)]=(m[2],m[3].split(' //')[0].strip())
def regs(s):return {'x'+x for x in re.findall(r'\b[wx](\d+)\b',s)}
def ud(pc):
 op,args=ins[pc]; parts=[p.strip() for p in args.split(',')];use=regs(args);defs=set()
 if op in {'bl','blr'}:return {'x0','x1','x2'}, {'x'+str(i) for i in range(19)}|{'x30'}
 if op in {'cmp','cmn','tst','ret','b','br','cbz','cbnz','tbz','tbnz'} or op.startswith('b.') or op.startswith(('str','stur','stp')):return use,defs
 if parts and re.fullmatch(r'[wx]\d+',parts[0]):
  defs=regs(parts[0]);use=regs(','.join(parts[1:]));
  if op in {'ldp'}:defs|=regs(parts[1]);use=regs(','.join(parts[2:]))
  if op=='movk':use|=defs
 return use,defs
edges={}
for pc,(op,args) in ins.items():
 e=[] if op in {'b','br','ret'} else [pc+4]
 if op=='b' or op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
  targets=re.findall(r'0x([0-9a-f]+)',args.split('<')[0]);e += [int(targets[-1],16)] if targets else []
 edges[pc]=[v for v in e if v in ins]
parents={pc:set() for pc in ins}
for pc,es in edges.items():
 for v in es:parents[v].add(pc)
reach={pc:{'x22':set(),'x13':set()} for pc in ins}
changed=True
while changed:
 changed=False
 for pc in ins:
  for reg in ['x22','x13']:
   new=set()
   for p in parents[pc]:new|={p} if reg in ud(p)[1] else reach[p][reg]
   if new != reach[pc][reg]:reach[pc][reg]=new;changed=True
live={pc:set() for pc in ins};changed=True
while changed:
 changed=False
 for pc in reversed(ins):
  u,d=ud(pc);new=(u | (set().union(*(live[e] for e in edges[pc]))-d)) & {'x22','x13'}
  if new!=live[pc]:live[pc]=new;changed=True
sites=[0x3210,0x3214,0x3220,0x322c,0x4a7c,0x4ba4,0x4ba8]
assert ins[0x4ba8][0]=='b' and edges[0x4ba8]==[0x3214]
assert 'x22' in live[0x3220] and 'x13' in live[0x3214]
assert 0x3210 in reach[0x3214]['x22'] and 0x4ad0 in reach[0x3214]['x22']
for pc in [0x4a30,0x4b58]:assert ins[pc]==('and','w13, w8, #0xfff')
for pc in [0x4a34,0x4b5c]:assert ins[pc]==('subs','w8, w22, w13')
rec=[pc for pc,(op,args) in ins.items() if op=='sub' and args=='w22, w22, w13']
result={'request':'post-xKDiTz','P_sha256':hashlib.sha256(Path('/workspaces/kprog-raw/agenerr82/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.proof.o').read_bytes()).hexdigest(),'instructions':len(ins),'recurrence_sites':[hex(p) for p in rec], 'recurrence':'W22_next = (W22 - W13_returned) modulo 2^32; W writes zero extend; SUB retains NZCV', 'fill_entries':{hex(p):{'instruction':ins[p], 'predecessors':[hex(v) for v in sorted(parents[p])], 'reaching_defs':{r:[hex(v) for v in sorted(reach[p][r])] for r in reach[p]},'live_in':sorted(live[p])} for p in sites},'fill_bound':'At P+0x4a30/0x4b58 W13 = (low32((X8>>32)+1)) & 4095. Successful unsigned SUBS guard ensures W22 >= W13. CBZ excludes zero. Destination offset is (W22-W13)&16383. Entry P+0x4ba8 preserves W22 and W13, and bypasses P+0x3210.', 'liveness':'X13 is consumed by P+0x3214 into W2 and caller-clobbered at memset; X22 is callee-saved and read by P+0x322c after the fill. Never replace W22 with W13 or a fresh capacity.', 'tag_treatment':'Tag loads retained; measured tag 11 alone is not used as a source proof.', 'lowering':'For limit=(u32)displacement&4095, fixed iterator 0..4094 with exit next>=limit writes exactly byte positions 0..limit-1. No outer register or flag is modified.'}
(R/'static-fill.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'instructions':len(ins),'recurrence_sites':len(rec),'shared_entry_checked':True,'liveness_checked':True}))
