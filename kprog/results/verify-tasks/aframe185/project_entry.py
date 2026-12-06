from pathlib import Path
import gzip,re,json
R=Path('/workspaces/kprog-raw/aframe185');e=json.loads((R/'field-first-uses.json').read_text());live={v['field'] for v in e['fields'] if v['direct_read_before_definition']};allclasses=set();projected=set();count=0;tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');pat=re.compile(r'^(?:from \d+ to )?8123: (.*)')
def consume(s):
 global count
 m=pat.match(s)
 if not m or m[1].lstrip().startswith('('):return
 s=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',m[1].strip());ms=list(tokens.finditer(s));r={t[1]:s[t.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip() for i,t in enumerate(ms)}
 if not r:return
 count+=1;allclasses.add(tuple(sorted(r.items())));projected.add(tuple(sorted((k,v) for k,v in r.items() if k in live)))
with gzip.open(R/'diagnostic/full-state.log.gz','rb') as f:
 tail=b''
 while chunk:=f.read(1048576):
  parts=(tail+chunk.replace(b'\0',b'\n')).split(b'\n');tail=parts.pop()
  for b in parts:consume(b.decode(errors='replace'))
 if tail:consume(tail.decode(errors='replace'))
o=dict(B=8123,records=count,classes=len(allclasses),classes_retaining_direct_read_varying_fields=len(projected),retained_varying_fields=sorted(live),interpretation='Diagnostic projection only. Direct-frame analysis does not prove the absence of indirect reads. Native slot 6 remains live.')
(R/'entry-projection.json').write_text(json.dumps(o,indent=2)+'\n');print('entry projection',count,len(allclasses),len(projected))
