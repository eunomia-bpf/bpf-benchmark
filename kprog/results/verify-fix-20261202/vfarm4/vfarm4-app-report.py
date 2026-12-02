from pathlib import Path
import collections,datetime,gzip,hashlib,json,shutil,subprocess,sys,os
V=Path('/workspaces/kprog-raw/verify-arm64-20261202');R=Path('/workspaces/repository/kprog/results/verify-baseline-arm64-20261202');app=sys.argv[1]
rows=[l.split('\t') for l in (V/'requests.tsv').read_text().splitlines() if l.split('\t')[1]==app];assert rows
eligible=[r for r in rows if r[3]];counts=collections.Counter();control=['run\tapp\tpost\tentry\tcheck6_accepted\tcontrol_status\tmatch'];issues=[]
for r in eligible:
 key=r[0]+'-'+r[2];c=json.loads((V/'verdicts-control'/(key+'.json')).read_text());h=json.loads((V/'verdicts-head'/(key+'.json')).read_text())
 assert c['status'] in ['accepted','refused'] and h['status'] in ['accepted','refused'],key
 assert (c['status']=='accepted')==(r[6]=='1'),key
 counts['check6_accepted']+=r[6]=='1';counts['control_accepted']+=c['status']=='accepted';counts['head_accepted']+=h['status']=='accepted';counts['head_refused']+=h['status']=='refused'
 control.append('\t'.join([r[0],r[1],r[2],r[3],r[6],c['status'],'1']))
for kind in ['control','head']:
 dest=R/kind/'raw';dest.mkdir(parents=True,exist_ok=True)
 for r in eligible:
  key=r[0]+'-'+r[2]
  for ext in ['.json','.log.gz']:
   p=V/f'verdicts-{kind}'/(key+ext);target=dest/p.name
   if not target.exists():os.link(p,target)
   else:assert os.path.samefile(p,target) or p.read_bytes()==target.read_bytes(),str(target)
   if ext=='.log.gz':
    try:gzip.open(p,'rt').read()
    except Exception as e:
     if kind=='head':raise
     issues.append(dict(file=p.name,error=str(e)))
request=V/'app-requests'/app;request.mkdir(parents=True,exist_ok=True);(request/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in rows))
out=R/'apps'/app;out.mkdir(parents=True,exist_ok=True)
subprocess.run(['python3','kprog/verify/groups.py',str(request),str(V/'verdicts-head'),str(out),str(V/'gen-head')],check=True,stdin=subprocess.DEVNULL)
shutil.copyfile(request/'requests.tsv',out/'requests.tsv');(out/'control.tsv').write_text('\n'.join(control)+'\n')
image=Path('/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image');assert hashlib.md5(image.read_bytes()).hexdigest()=='065adde5e59bd2c7e5849a33265ac514'
j=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),application=app,source_identity_reference_commit='d046ba65a7b1635b662806e5da7563f742a91f26',generation_receipt_commit='d1bc7ed2d6de556bfcc18290b39d026fece58e32',requests=len(rows),with_P=len(eligible),no_P=len(rows)-len(eligible),counts=counts,control_matches=len(eligible),control_log_readability=issues,verification_kernel_md5='065adde5e59bd2c7e5849a33265ac514',verify_b_sha256=hashlib.sha256((V/'bin/verify-b').read_bytes()).hexdigest())
(out/'summary.json').write_text(json.dumps(j,indent=2)+'\n')
(out/'README.md').write_text(f'# {app}: arm64 per-program verification\n\nCheck 6: {counts["check6_accepted"]}/{len(eligible)} accepted. Recorded-B control: {counts["control_accepted"]}/{len(eligible)}. HEAD B at `d046ba65a7`: {counts["head_accepted"]}/{len(eligible)}. The request set has {len(rows)-len(eligible)} additional requests with no recorded P.\n\nAll {len(eligible)} recorded-B control verdicts match check 6. Each request with P has its own stock-verifier load in an arm64 guest of the kprog kernel. `summary.json` records the kernel and loader digests. Input and B digests are in the generation receipt `d1bc7ed2d6de`.\n\n`verdicts.tsv` and `groups.md` contain the HEAD verdicts and refusal groups; `control.tsv` contains the control comparison. Raw verdict JSON and compressed logs are in `../../head/raw` and `../../control/raw`.\n')
print(json.dumps(j,indent=2),flush=True)
