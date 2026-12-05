from pathlib import Path
import csv,json,gzip,hashlib,re,subprocess,datetime,collections
ROOT=Path('/workspaces/repository'); RAW=Path('/workspaces/kprog-raw/amapmath4')
prior=json.loads((ROOT/'kprog/results/verify-tasks/amapmath2/evidence.json').read_text())
own=json.loads((ROOT/'kprog/results/verify-tasks/amapmath3/ownership.json').read_text())
rows=[r for r in csv.DictReader((ROOT/'kprog/results/verify-tasks/sregen1/programs.tsv').open(),delimiter='\t') if r['arch']=='arm64' and 'math between map_value' in r['first_refusal']]
assert len(rows)==15
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
groups={}; programs=[]
for r in rows:
 d=Path(r['B']).parent; ps=sha(d/'trusted_arm64.proof.o')
 matches=[k for k,g in prior['groups'].items() if g['P_sha256']==ps];assert len(matches)==1
 k=matches[0];g=prior['groups'][k];o=own['groups'][k]
 meta=json.loads((d/'artifacts.json').read_text()); shape=next(m for m in meta['maps'] if m['name']==o['map']);assert shape==o['map_shape']
 log=gzip.open(r['verifier_log'],'rt').read().splitlines()
 assert r['first_refusal'] in log
 j=log.index(r['first_refusal']); assert log[j-1].startswith(r['B_index'][1:]+':')
 assert r['status']=='refused'
 psite='0xaf8' if k=='post-5sOQk2' else '0x7c8'
 record=dict(request=r['request'],application=r['application'],group=k,P_site=psite,B_index=r['B_index'],before='refused',after='refused',source_commit=r['source_commit'],P_sha256=ps,B_sha256=sha(r['B']),B_digest=r['B_digest'],B=r['B'],retained_log=r['verifier_log'],log_sha256=sha(r['verifier_log']),processed=r['processed'],comparison=r['comparison'])
 programs.append(record)
 if k in groups:continue
 off=1360 if k=='post-5sOQk2' else 6208
 i=next(i for i,l in enumerate(log) if f'+{off})' in l and '*(u32' in l and '0xffffffff' in l)
 wrap=next(i for i,l in enumerate(log) if re.search(r'w.*\+= -10',l))
 selection=next(i for i,l in enumerate(log) if re.search(r'w.*\+= -127',l))
 # Validate the named native instructions directly in the current retained P.
 dis=subprocess.check_output(['llvm-objdump-18','-dr',str(d/'trusted_arm64.proof.o')],text=True)
 native=[]
 for label in ['read_and_error','selection','consumer']:
  for line in g['native_regions'][label]:
   pc=line.strip().split(':')[0]
   found=[l for l in dis.splitlines() if re.match(r'\s*'+pc+r':',l)]
   assert found and any(line.strip()==l.strip() for l in found),(k,pc)
   native.append(line)
 proof=RAW/(k+'-P.dis');proof.write_text(dis)
 groups[k]=dict(requests=[],entry=g['entry'],P_site=psite,P_sha256=ps,initializer=g['initializer'],size_load=g['size_load'],size_field=g['size_field'],absolute_map_value_offset=g['absolute_map_value_offset'],map_shape=shape,native_regions={x:g['native_regions'][x] for x in ['read_and_error','selection','consumer']},checker_excerpts=dict(unrestricted_reload=log[i:i+9],wrapped_subtraction=log[wrap-2:wrap+2],selection=log[selection-2:selection+2],refusal=log[j-6:j+2]),B_index=r['B_index'],processed=r['processed'],ownership_evidence='kprog/results/verify-tasks/amapmath3/ownership.json',cause='The mutable map reload is unrestricted. The recorded checker path reads 9; native 32-bit subtraction by 10 produces 0xffffffff; the native conditional selection subtracts 127 to produce zero-extended 0xffffff80. The map-pointer addition has that offset. The source comparison handles the small size by recording an error and continues to the selection; it supplies no map-size upper bound at this use.',reachability_limit='This is a retained static checker trace. No runtime execution of the path is claimed.',production_decision='Preserve the reload and integer arithmetic. An initializer-derived bound requires an established contract covering external map writers; a new comparison, clamp, mask or refusal would change P semantics.')
for r in programs:groups[r['group']]['requests'].append(r['request'])
assert sorted(len(g['requests']) for g in groups.values())==[1,14]
evidence=dict(task='amapmath4',time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),analysis_base=subprocess.check_output(['git','-C','/var/tmp/kprog-worktrees/kprog-amapmath4','rev-parse','HEAD'],text=True).strip(),retained_source_commit=rows[0]['source_commit'],counts={'tetragon_named_cohort':{'accepted_before':0,'refused_before':15,'accepted_after':0,'refused_after':15}},generations=0,loads=0,production_changes=0,groups=groups)
(RAW/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
with (RAW/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(programs[0]),delimiter='\t');w.writeheader();w.writerows(programs)
(RAW/'counts.tsv').write_text('application\tscope\taccepted_before\trefused_before\taccepted_after\trefused_after\ntetragon\tnamed cohort\t0\t15\t0\t15\n')
print('Validated: 15 retained P/B/log identities; current P regions; 14+1 groups; maps match ownership evidence.')
