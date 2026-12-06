from pathlib import Path
import ast,csv,hashlib,json,struct,subprocess
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/agenerr116');OUT=ROOT/'kprog/results/verify-tasks/agenerr116'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
def run(args):
 p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 assert p.returncode==0,(args,p.returncode,p.stderr[-1000:])
 return p.stdout
mapper=ast.parse((ROOT/'kprog/results/verify-tasks/aframe175/summarize.py').read_text())
f=next(n for n in mapper.body if isinstance(n,ast.FunctionDef) and n.name=='mapping')
exec(compile(ast.Module(body=[f],type_ignores=[]),'<retained mapper>','exec'))
(OUT/'mapping.py').write_text('from pathlib import Path\nimport struct\nfrom elftools.elf.elffile import ELFFile\n\n'+ast.unparse(f)+'\n')
old=json.load(open(ROOT/'kprog/results/verify-tasks/aframe175/instruction-evidence.json'))
selected=[r for r in old if r['next_step']=='agenerr'];assert len(selected)==2
capture=ROOT/'kprog/results/verify-tasks/aframe178';C=Path('/workspaces/kprog-raw/aframe178/post-zI4Shd')
identity=json.load(open(capture/'artifact-identity.json'))[1]
assert identity['request'].endswith('post-zI4Shd')
hist=json.load(open(C/'histogram.json'));classes=json.load(open(capture/'post-zI4Shd-entry-classes.json'))
records=[]
for row in selected:
 cmp=run(['python3',str(T/'bsame.py'),identity['B'],row['B']]).strip();assert cmp.startswith('same ')
 indexed=json.loads(run(['python3',str(T/'vindex.py'),'lookup',row['B'],row['context']]))
 dc=json.loads(json.load(open(capture/'index-before.json'))[1]['index']['context']);rc=json.loads(indexed['context'])
 diffs={k:dict(request=rc.get(k),diagnostic=dc.get(k)) for k in rc.keys()|dc.keys() if rc.get(k)!=dc.get(k)}
 mapdiff=[]
 for name in {m['name'] for m in rc['maps']}|{m['name'] for m in dc['maps']}:
  a=next((m for m in rc['maps'] if m['name']==name),None);b=next((m for m in dc['maps'] if m['name']==name),None)
  if a!=b:mapdiff.append(dict(name=name,request=a,diagnostic=b))
 ns=list(dict.fromkeys([38282]+[v['B'] for v in hist['top'][:12]]+[v['B'] for v in classes['entries']]))
 maps=[dict(B=n,**mapping(row['B'],'B'+str(n))) for n in ns]
 dis=run(['llvm-objdump-18','-d',row['mapping']['native_proof']]);native={}
 for line in dis.splitlines():
  h=line.strip().split(':',1)
  if len(h)==2:
   try:native[int(h[0],16)]=line.strip()
   except ValueError:pass
 for m in maps:
  if m.get('P'):m['native_instruction']=native.get(int(m['P'],16))
 (R/(row['request']+'-native-region.txt')).write_text('\n'.join(v for k,v in native.items() if 0x3600<=k<=0x3810)+'\n')
 records.append(dict(request=row['request'],source_commit=row['source_commit'],verify_commit=row['verify_commit'],B=row['B'],B_sha256=sha(row['B']),comparison_with_diagnostic=cmp,index=indexed,context=row['context'],context_sha256=sha(row['context']),context_differing_fields=sorted(diffs),map_context_differences=mapdiff,mapping=maps))
proof=dict(diagnostic_only=True,reused_existing_capture=True,new_generation_count=0,new_diagnostic_count=0,new_verdict_load_count=0,diagnostic_identity=identity,diagnostic_summary=json.load(open(capture/'diagnostic-summary.json'))[1],captured_instruction_visits=hist['captured_instruction_visits'],distinct_instruction_indices=hist['distinct_instructions'],leading_sites=[{k:v for k,v in r.items() if k!='sample_states'} for r in hist['top']],entry_classes=classes['entries'],requests=records)
(OUT/'instruction-evidence.json').write_text(json.dumps(proof,indent=2)+'\n')
(OUT/'index-lookups.json').write_text(json.dumps([r['index'] for r in records],indent=2)+'\n')
(OUT/'comparisons.tsv').write_text('request\tcomparison\tdiagnostic_request\n'+''.join(r['request']+'\t'+r['comparison_with_diagnostic']+'\t'+identity['request']+'\n' for r in records))
files=[capture/n for n in ['artifact-identity.json','index-before.json','diagnostic-summary.json','post-zI4Shd-entry-classes.json','source-map.json']]+[C/'histogram.json',C/'full-state.log.gz']
(OUT/'input-checksums.tsv').write_text('sha256\tpath\n'+''.join(sha(p)+'\t'+str(p)+'\n' for p in files))
(OUT/'counts.tsv').write_text('application\tbefore_accepted\tafter_accepted\ttotal\n'+''.join(f'{a}\t{n}\t{n}\t{d}\n' for a,n,d in [('BCC',23,23),('Cilium',27,28),('Katran',1,1),('OTel',6,13),('Tetragon',66,115),('Tracee',137,169),('All',260,349)]))
for r in records:
 print(r['request'].rsplit('-',1)[-1],r['comparison_with_diagnostic'],r['index']['verdict'])
print('captured visits',hist['captured_instruction_visits'],'indices',hist['distinct_instructions'])
for n in [38282,38287,39427,39483]:
 m=next(x for x in records[0]['mapping'] if x['B']==n);print('B'+str(n),m.get('P'),m.get('native_instruction'))
print('context differences',records[0]['context_differing_fields'],records[0]['map_context_differences'])
