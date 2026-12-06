from pathlib import Path
import csv,json,subprocess,importlib.util
R=Path('/workspaces/kprog-raw/arange134');base=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
spec=importlib.util.spec_from_file_location('mapping',base/'kprog/results/verify-tasks/agenerr116/mapping.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
groups={x['request']:x for x in csv.DictReader(open(base/'kprog/results/verify-tasks/aframe175/first-refusals.tsv'),delimiter='\t')}
scope=[l.split('\t') for l in (base/'kprog/results/verify-tasks/arange30/requests.tsv').read_text().splitlines()]
scope += [l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()][2:]
out=[]
for row in scope:
 key=row[0]+'-'+row[2];rs=[x for x in idx if x['request']==key];accepted=[x for x in rs if x['verdict']=='accepted'];latest=max(accepted or rs,key=lambda x:x['time']);x=dict(request=key,application=row[1],retained=latest,protected_acceptance=bool(accepted));g=groups.get(key)
 if g:x['aframe175_group']=dict(B=g['B_instruction'],P=g['P_region'],actual_load_request=g['actual_load_request'])
 elif row[2] in ['post-3JT6pR','post-7d0EC6']:x['aframe175_group']=dict(B='B23802',P='0xd90',via='aframe161 representative named in aframe175 actual_load_request')
 else:x['aframe175_group']=None
 p=subprocess.run(['python3',str(T/'vlog.py'),latest['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0;pout=p.stdout.strip();x['vlog']=pout;fields=pout.split('\t')
 if not accepted and Path(latest['object']).exists():x['source_mapping']=mod.mapping(latest['object'],fields[2])
 elif not accepted:x['source_mapping']=dict(P=None,reason='retained object path absent; recorded log and aframe175 group retained')
 else:
  gen=json.loads((Path(latest['object']).parent/'gen.json').read_text());c=gen.get('source_commit_end',gen.get('source_commit'));p=subprocess.run(['git','merge-base','--is-ancestor',c,'master'],cwd=base,stdin=subprocess.DEVNULL);x['acceptance_source']=c;x['acceptance_on_master']=p.returncode==0
 out.append(x)
(R/'cohort-mappings.json').write_text(json.dumps(out,indent=2)+'\n')
with (R/'cohort-groups.tsv').open('w') as f:
 f.write('request\tapplication\taframe175_B\taframe175_P\tlatest_verdict\tlatest_B\tlatest_P_region\n')
 for x in out:
  g=x.get('aframe175_group') or {};f.write('\t'.join([x['request'],x['application'],g.get('B','not-listed'),g.get('P','not-listed'),x['retained']['verdict'],x['vlog'].split('\t')[2],str(x.get('source_mapping',{}).get('P','accepted'))])+'\n')
print('cohort requests',len(out),'aframe175 mapped',sum(x['aframe175_group'] is not None for x in out),'protected acceptances',sum(x['protected_acceptance'] for x in out))
rep=out[:2];e=dict(candidate_commit='21f5b3be1e',retained_commit='06607457e6',representatives=[dict(request=x['request'],vlog=x['vlog'],mapping=x['source_mapping']) for x in rep],actual_native_store='P0xba0',source_evidence='arm64_copy_region_plan maps P0xba0 to the width-64 emitted store; preceding native label/comment is P0xb98',measured_state=dict(B19806='origin scalar unsigned 0..0xffffffff at fp-456',B19805='native X11 index 208 in R8',B19857='saved destination reload at fp-440 before width-64 store'),change='retain invariant origin identity at P0xb94; keep original store addition and clamp')
(R/'instruction-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
