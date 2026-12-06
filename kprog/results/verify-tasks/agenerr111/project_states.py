import gzip,re,json
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr111');rows=[];tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open('/workspaces/kprog-raw/agenerr108/diagnostic/full-state.log.gz','rt') as f:
 for line in f:
  if not line.startswith('20287: ') or line[7:].lstrip().startswith('('):continue
  line=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',line.strip());ts=list(tok.finditer(line));rows.append({t[1]:line[t.end():ts[i+1].start() if i+1<len(ts) else len(line)].strip() for i,t in enumerate(ts)})
fields=json.loads(Path('/workspaces/kprog-raw/agenerr109/measured-state-classes.json').read_text())['varying_fields'];first=json.loads(Path('/workspaces/kprog-raw/agenerr110/field-first-access.json').read_text())
def classes(drop=()):return len({tuple(sorted((k,v) for k,v in row.items() if k not in drop)) for row in rows})
# fp-120 is tag slots20..23; fp-144 slots16..19; fp-152 slots8..15.
# Native entry live slots3,4,5,26 occur in other words.
drop=['fp-120','fp-144','fp-152']
out=dict(before_records=len(rows),before_classes=classes(),projected_classes_after_dead_tag_normalization=classes(drop),projection_only=True,after_B_capture_classes=None,normalized_packed_fields=drop,live_native_words=[-264,-256,-248,-80],live_tag_slots=[3,4,5,26],fields={f['field']:dict(entry_classes=f['classes'],first_reads=[dict(B=x['B'],P=x['mapping'].get('P')) for x in first[f['field']]['first_reads']],overwrites=[dict(B=x['B'],P=x['mapping'].get('P')) for x in first[f['field']]['overwrites_before_read']]) for f in fields})
(R/'entry-class-projection.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='fields'}))
