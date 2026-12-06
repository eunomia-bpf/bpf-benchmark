from pathlib import Path
import json,csv,collections
R=Path('/workspaces/kprog-raw/aframe168');P=Path('/workspaces/kprog-raw/aframe165');rows=[]
for p in sorted((P/'gen').glob('*/generation.log')):
 cmds=[]
 for l in p.read_text(errors='replace').splitlines():
  try:v=json.loads(l)
  except ValueError:continue
  if 'command' in v:cmds.append(v)
 if not cmds or cmds[-1].get('returncode')==0:continue
 d=cmds[-1];a=d['command'];g=json.loads((p.parent/'gen.json').read_text());stage='C to unoptimized LLVM IR' if '-emit-llvm' in a else 'LLVM O2 optimization' if Path(a[0]).name=='opt-18' else 'other';assert 'out of memory' in d['stderr']
 rows.append(dict(request=p.parent.name,application=g['app'],source_commit=g['source_commit'],entry=g['entry'],stage=stage,returncode=d['returncode'],seconds=g['seconds'],address_space_limit_kib=6291456,maximum_resident_kib=None,peak_evidence='not recorded: command records contain command, returncode, stdout and stderr only',diagnostic='LLVM ERROR: out of memory; Allocation failed',generation_log=str(p),output_published=False))
(R/'allocation-errors.json').write_text(json.dumps(rows,indent=2)+'\n')
first=[r for r in rows if any(r['request'].endswith('post-'+s) for s in ['5VMIVk','9J99bs','DhFDLr'])];(R/'initial-three-allocation-errors.json').write_text(json.dumps(first,indent=2)+'\n')
with (R/'allocation-errors.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
print('allocation errors',len(rows),'stages',dict(collections.Counter(x['stage'] for x in rows)),'initial three',len(first),'historical peaks unrecorded')
