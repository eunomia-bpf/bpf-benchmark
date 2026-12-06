from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/aframe188');P=Path('/workspaces/kprog-raw/aframe185');pat=re.compile(r'^(?:from \d+ to )?(\d+): (.*)');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');wanted={8123,8593,8599,8648,9611,9612,10517,11264,22095};samples=collections.defaultdict(list)
def consume(line):
 m=pat.match(line)
 if not m or int(m[1]) not in wanted or m[2].lstrip().startswith('('):return
 text=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',m[2].strip());ts=list(tok.finditer(text));row={t[1]:text[t.end():ts[i+1].start() if i+1<len(ts) else len(text)].strip() for i,t in enumerate(ts)}
 if row:samples[int(m[1])].append(row)
with gzip.open(P/'diagnostic/full-state.log.gz','rb') as f:
 tail=b''
 while chunk:=f.read(1048576):
  parts=(tail+chunk.replace(b'\0',b'\n')).split(b'\n');tail=parts.pop()
  for line in parts:consume(line.decode(errors='replace'))
 if tail:consume(tail.decode(errors='replace'))
entry=samples[8123];groups={}
for keys in [('fp-16','fp-312','fp-320','fp-376','fp-192'),('fp-16','fp-312','fp-320'),('fp-16','fp-320'),('fp-320',)]:
 groups[','.join(keys)]=len({tuple((k,r.get(k)) for k in keys) for r in entry})
out=dict(source_commit='aa16b20cc85dd01d59865685080d5d5ba25441ab',diagnostic_only=True,projected_classes=groups,snapshot_counts={k:len(v) for k,v in samples.items()},samples=samples)
(R/'capture-projection.json').write_text(json.dumps(out,indent=2)+'\n');print('projections',groups);print('snapshot counts',out['snapshot_counts'])
