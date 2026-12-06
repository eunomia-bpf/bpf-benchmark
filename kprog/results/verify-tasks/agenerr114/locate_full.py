from pathlib import Path
import gzip,re,collections,json
r=Path('/workspaces/kprog-raw/agenerr114'); full=collections.Counter();inc=collections.Counter();styles=collections.Counter()
pat=re.compile(r'^(?:from \d+ to )?(\d+): (.*)');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(r/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);v=m[2]
  if v.lstrip().startswith('('):styles['instruction']+=1;continue
  if 'fp-' in v:full[n]+=1
  elif tok.search(v):inc[n]+=1
out={'full_record_total':sum(full.values()),'full_record_instructions':len(full),'near_entry':[(n,c) for n,c in full.items() if 22540<=n<=22620],'near_hotspot':[(n,c) for n,c in full.items() if 22650<=n<=22730],'top_full':full.most_common(15),'incremental_near_entry':[(n,c) for n,c in inc.items() if 22570<=n<=22580]}
(r/'full-record-locations.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
