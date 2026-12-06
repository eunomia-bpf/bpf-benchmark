from pathlib import Path
import gzip,re,collections,json
R=Path('/workspaces/kprog-raw/agenerr113');p=Path('/workspaces/kprog-raw/agenerr112/diagnostic/full-state.log.gz');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');original=set();projected=set();counts=collections.Counter()
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(?:from \d+ to )?20015: (.*)',line)
  if not m or m[1].lstrip().startswith('(') or 'fp-' not in m[1]:continue
  line=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',m[1].strip());fields=list(tokens.finditer(line));row={v[1]:line[v.end():fields[i+1].start() if i+1<len(fields) else len(line)].strip() for i,v in enumerate(fields)}
  if not row:continue
  counts['complete_records']+=1;original.add(tuple(sorted(row.items())))
  for k in ['fp-120','fp-136','fp-152']:row.pop(k,None)
  projected.add(tuple(sorted(row.items())))
out=dict(P='0x2f5c',B=20015,complete_records=counts['complete_records'],before_observed_classes=len(original),projection_ignoring_three_dead_tag_fields=len(projected),projection_is_not_after_measurement=True,after_observed_classes=None)
assert len(original)==2475;(R/'class-projection.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
