from pathlib import Path
import bisect, collections, gzip, hashlib, json, re, struct, tarfile
R=Path('/workspaces/kprog-raw/atetframe298')
archive=R/'atetframe298-diagnostic-result.tar.gz'
assert archive.is_file(), 'diagnostic result not yet present'
out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(archive) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in ('..','.')
  with (out/m.name).open('wb') as dst:
   import shutil
   shutil.copyfileobj(t.extractfile(m),dst)
ident=json.loads((out/'identity.json').read_text())
assert ident['diagnostic'] and ident['indexed_verdict_unchanged']
assert ident['source_commit']=='93fe750aa9c47596260726dec96a005d861fe5b0'
assert ident['request']=='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
assert ident['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert ident['verify_b_sha256']==hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
counts=collections.Counter();pat=re.compile(r'^(\d+): \(');tok=re.compile(r'\b(R\d+(?:_w)?|fp-\d+)=')
state={};targets=[5155,7679,8204,15510];visits=collections.Counter();forms={n:collections.defaultdict(collections.Counter) for n in targets};tail=collections.deque(maxlen=16)
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  tail.append(line)
  if line.startswith('mark_precise:'):continue
  match=pat.match(line)
  if line.startswith('from '):state={};s=line.split(':',1)[1]
  elif match:s=line.split(';',1)[1] if ';' in line else ''
  elif re.match(r'^\d+: ',line):s=line.split(':',1)[1]
  else:continue
  ms=list(tok.finditer(s))
  for k,m in enumerate(ms):state[m[1].removesuffix('_w')]=s[m.end():ms[k+1].start() if k+1<len(ms) else len(s)].strip()
  if match:
   n=int(match[1]);counts[n]+=1
   if n in forms:
    visits[n]+=1
    for k in ['fp-264','fp-280','fp-344']:
     if k in state:forms[n][k][state[k]]+=1
rows=json.loads((R/'btf-lines.json').read_text());locs=[x['B'] for x in rows]
source=Path(json.loads((R/'source-map.json').read_text())['reference_source']);lines=source.read_text().splitlines();pc_by_line={};pc=None
for i,l in enumerate(lines,1):
 m=re.fullmatch(r'arm64_l_([0-9a-f]+):',l)
 if m:pc='0x'+m[1]
 pc_by_line[i]=pc
def loc(n):
 row=rows[bisect.bisect_right(locs,n)-1]
 return dict(P=pc_by_line.get(row['line']),line=row['line'],text=row['text'])
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit=ident['source_commit'],captured_instruction_records=sum(counts.values()),distinct_instructions=len(counts),top=[dict(B=n,visits=c,location=loc(n)) for n,c in counts.most_common(12)],targets={str(n):dict(visits=visits[n],location=loc(n),form_counts={k:len(v) for k,v in forms[n].items()},forms={k:dict(v) for k,v in forms[n].items()}) for n in targets},scope='Rotating diagnostic capture; reconstructed snapshots describe captured records.')
(R/'diagnostic-summary.json').write_text(json.dumps(report,indent=2)+'\n');(R/'diagnostic-tail.log').write_text(''.join(tail))
print('Diagnostic records',report['captured_instruction_records'],'distinct instructions',report['distinct_instructions'])
print('Top',[(x['B'],x['location']['P'],x['visits']) for x in report['top'][:3]])
for n in targets:print('B'+str(n),'visits',visits[n],'form counts',report['targets'][str(n)]['form_counts'])
