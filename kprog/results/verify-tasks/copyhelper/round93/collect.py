import collections,json,re,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/copyhelper92');out=Path('/workspaces/kprog-raw/copyhelper93')
source=json.loads((raw/'frame-diagnostic.json').read_text());width=json.loads((raw/'width-frame-diagnostic.json').read_text())
def stack_rows(path):
 s=path.read_text();m=re.search(r'^stack:\n(.*?)(?=^\S)',s,re.M|re.S); rows=[]
 for entry in re.findall(r'\{(.*?)\}',m[1],re.S):
  d={k:v.strip() for k,v in re.findall(r'(?:^|,)\s*(\w+):\s*([^,}\n]+)',entry)}
  if int(d.get('size','0')):rows.append({k:int(d[k]) for k in ('id','size','offset')})
 return rows
before=stack_rows(Path('/var/tmp/kprog-tmp/copyhelper92/measurement/measured.mir'));after=stack_rows(Path('/var/tmp/kprog-tmp/copyhelper92/measurement/frame.mir'))
boundaries=[c for r in source['records'] for c in r.get('before_reuse_scalar_regions',[]) if 'split_exit' in c]
requests=[]
for req in ('post-fg2gAp','post-vGBOlO'):
 key='x86_kvm_corpus_20261201_164031_677736-'+req;obj=raw/'gen-x86'/key/'trusted_x86.bpf.o';context=raw/(key+'.context.json')
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(obj),str(context)],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
 indexed=json.loads(p.stdout);gen=json.loads((raw/'gen-x86'/key/'gen.json').read_text())
 requests.append(dict(request=req,application='tetragon',comparison=(raw/(key+'.bsame.txt')).read_text().strip(),generation={k:gen[k] for k in ('status','source_commit','source_commit_end','source_diff','source_diff_end')},index={k:indexed.get(k) for k in ('verdict','key','B_digest','task','matching_loads','log','object','time')},frames=json.loads((raw/(key+'.frames.json')).read_text())))
evidence=dict(source_commit=source['source_commit'],verify_source=(raw/'verify-source.txt').read_text().strip(),pipeline_exit=(raw/'pipeline.exit').read_text().strip(),width_only_commit=width['source_commit'],width_only_frames=width['frames'],candidate_frames=source['frames'],frame_delta=source['frames'][0]-width['frames'][0],storage_count=len(before),storage_width_histogram=dict(collections.Counter(x['size'] for x in before)),pre_layout_objects=before,laid_out_objects=after,boundary_splits=boundaries,requests=requests,first_refusal=dict(instruction='B5',processed=6,offset=-544,size=8,stack_limit=512),actual_loads_this_session=0,next_measured_contributor=dict(pre_layout_object=next(x for x in before if x['id']==399),boundary=next(x for x in boundaries if x['split_exit']==399),layout_ordinal=next(i for i,x in enumerate(before) if x['id']==399)))
(out/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print('candidate frame',source['frames'],'width-only',width['frames'],'delta',evidence['frame_delta'])
print('indexed verdicts',[(r['request'],r['index']['verdict']) for r in requests])
print('next contributor',evidence['next_measured_contributor'])
