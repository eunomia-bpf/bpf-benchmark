exec(open('/workspaces/kprog-raw/xframe193/analyze-capture.py').read().split('pattern=re.compile')[0])
import gzip,re,collections
counts=collections.Counter();state=collections.defaultdict(list)
with gzip.open('/workspaces/kprog-raw/xframe192/diagnostic/full-state.log.gz','rt') as f:
 for l in f:
  m=re.match(r'^(\d+): \(([a-f0-9]{2})\)',l)
  if m:counts[int(m[1])]+=1
seen=set();back=[]
for r in records:
 m=re.search(r'X86_SIM_X86_SUB_JCC\([^,]+, 0x([0-9a-f]+), 0x([0-9a-f]+)',r['text'])
 if m:
  pc,dest=map(lambda s:int(s,16),m.groups())
  if dest<=pc and (pc,dest) not in seen:
   seen.add((pc,dest));back.append({'source_P':hex(pc),'head_P':hex(dest),'B':r['B'],'visits':counts[r['B']],'source':r['text']})
back.sort(key=lambda r:r['visits'],reverse=True)
(R/'native-backedges.json').write_text(json.dumps(back,indent=2)+'\n')
for r in back[:12]:print(json.dumps(r))
for z in [31573,31576,31613,39350]:
 print('NEAR',z,json.dumps([r for r in records if z-8<=r['B']<=z+8]))
