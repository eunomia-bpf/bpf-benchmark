import hashlib, io, json, tarfile
from pathlib import Path
R=Path('/workspaces/kprog-raw/vguest')
records=json.loads((R/'audit-results.json').read_text())
cache={}
for r in records:
 if not r['input_manifests']:continue
 m=Path(r['input_manifests'][0]);archive=m.with_name(m.name.replace('-identity.json','-input.tar.gz'))
 if str(m) not in cache:
  fs=json.loads(m.read_text())['files'];small={}
  with tarfile.open(archive) as t:
   for member in t:
    if not member.isfile() or member.size>2_000_000:continue
    data=t.extractfile(member).read()
    if member.name in fs:assert hashlib.sha256(data).hexdigest()==fs[member.name],member.name
    if member.name.endswith(('.json','.tsv')):small[member.name]=data
  cache[str(m)]=(fs,small)
 fs,small=cache[str(m)];ctx=json.loads(next(x for x in json.loads((R/'audit-input.json').read_text()) if x['object']==r['object'] and x['log']==r['log'])['context'])
 request_rows=[line.split(chr(9)) for name,data in small.items() if name.endswith('.tsv') for line in data.decode().splitlines() if line.strip()]
 row=next(row for row in request_rows if len(row)>8 and row[0]+'-'+row[2]==r['request'])
 md=json.loads(small[row[5].removeprefix('/workspaces/')])
 art=json.loads(small[str(Path(r['object']).parent.relative_to('/workspaces'))+'/artifacts.json'])
 shape=[json.loads(data) for name,data in small.items() if name.endswith('/'+r['request']+'.json')]
 assert md['maps']==ctx['maps'] and md.get('globals',{})==ctx['globals']
 assert int(md['prog_type'])==int(ctx['prog_type']) and int(row[7] or 0)==ctx['expected_attach_type'] and int(row[8] or 0)==ctx['attach_btf_id']
 assert art['simulator_program']==ctx['simulator_program'] and art['simulator_object']==r['object']
 assert not ctx['inner_shapes'] or ctx['inner_shapes'] in shape
 assert ctx['verify_b_sha256'] in [digest for name,digest in fs.items() if name.endswith('/verify-b')]
 r['packaged_context_matches']=True
 r['input_archive']=str(archive)
# The local guest case has a retained per-program plan and job instead of a transfer archive.
for r in records:
 if r['input_manifests']:continue
 plan=Path(r['log']).parent.parent/'load-plan-arm64.json'
 v=next(v for v in json.loads(plan.read_text()) if v['key']==r['request'])
 ix=json.loads(v['index_add']);ctx=json.loads(Path(v['context']).read_text())
 assert v['object']==r['object'] and v['log']==r['log'] and v['status']==r['verdict']
 assert ix['object']==r['object'] and ix['log']==r['log'] and json.loads(ix['context'])==ctx
 r['local_launch_plan']=str(plan)
 r['local_plan_matches']=True
(R/'audit-results.json').write_text(json.dumps(records,indent=2)+chr(10))
print('packaged B and exact metadata/inner/program/loader/attach context matched',sum(x.get('packaged_context_matches',False) for x in records))
print('local launch plan matches',sum(x.get('local_plan_matches',False) for x in records))
