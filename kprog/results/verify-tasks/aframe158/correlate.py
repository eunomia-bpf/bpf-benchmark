from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/aframe158')
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
token=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def fields(l):
 s=l.split(';',1)[1].strip() if ';' in l else ''
 ms=list(token.finditer(s))
 return {m[1]:s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip() for i,m in enumerate(ms)}
out=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));slot=None;segment={};joint=collections.defaultdict(collections.Counter)
reads={11826:('R0','word2_fp232'),11833:('R5','word3_fp224'),11840:('R4','word4_fp216'),11847:('R1','word5_fp208')}
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m:continue
  n=int(m[1])
  if n==11717:
   v=fields(l).get('R0');slot=int(v) if v and v.isdigit() else None;segment={}
  elif not 11687<=n<=11900:slot=None
  if slot is None:continue
  if n in reads:
   reg,label=reads[n];v=fields(l).get(reg)
   if v:
    out[slot][label][v]+=1;segment[label]=v
    if n==11847 and len(segment)==4:joint[slot][tuple(segment[k] for _,k in reads.values())]+=1
report={'joint_metadata_values':{str(k):[{'word2_word3_word4_word5':list(values),'visits':count} for values,count in counts.items()] for k,counts in sorted(joint.items())},'association':'Each sample follows the most recent B11717 in one contiguous target-window segment; entries outside that window clear the association.','per_destination':{str(k):{label:dict(v) for label,v in fields.items()} for k,fields in sorted(out.items())}}
(R/'destination-correlations.json').write_text(json.dumps(report,indent=2)+'\n')
for k,v in report['per_destination'].items():print('slot',k,{label:len(values) for label,values in v.items()})
(R/'correlate.done').write_text('complete\n')
