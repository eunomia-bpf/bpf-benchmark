from pathlib import Path
import collections,datetime,gzip,hashlib,json,os,shutil,subprocess,sys
V=Path('/workspaces/kprog-raw/verify-arm64-20261202');R=Path('kprog/results/verify-baseline-arm64-20261202');app=sys.argv[1]
rows=[l.split('\t') for l in (V/'requests.tsv').read_text().splitlines() if l.split('\t')[1]==app];eligible=[r for r in rows if r[3]]
counts=collections.Counter();control=['run\tapp\tpost\tentry\tcheck6_accepted\tcontrol_status\tmatch'];issues=[];mismatches=[]
loads={k:j for line in (V/'arm64-baseline-load-receipts.jsonl').read_text().splitlines() if (j:=json.loads(line))['event']=='start' for k in j['keys']}
tool_counts=collections.Counter();paths=[]
def keep(path):paths.append(str(path))
for r in eligible:
 key=r[0]+'-'+r[2];c=json.loads((V/'verdicts-control'/(key+'.json')).read_text());h=json.loads((V/'verdicts-head'/(key+'.json')).read_text())
 assert c['status'] in ['accepted','refused'] and h['status'] in ['accepted','refused'],key
 match=(c['status']=='accepted')==(r[6]=='1');counts['control_matches']+=match
 counts['check6_accepted']+=r[6]=='1';counts['control_accepted']+=c['status']=='accepted';counts['head_accepted']+=h['status']=='accepted';counts['head_refused']+=h['status']=='refused'
 if not match:mismatches.append(dict(key=key,entry=r[3],check6_accepted=r[6]=='1',control_status=c['status']))
 tool_counts[loads[key]['verify_commit'] if key in loads else '444e260b4c']+=1
 control.append('\t'.join([r[0],r[1],r[2],r[3],r[6],c['status'],str(int(match))]))
for kind in ['control','head']:
 dest=R/kind/'raw';dest.mkdir(parents=True,exist_ok=True)
 for r in eligible:
  key=r[0]+'-'+r[2]
  for ext in ['.json','.log.gz']:
   p=V/f'verdicts-{kind}'/(key+ext);target=dest/p.name
   if not target.exists():os.link(p,target)
   else:assert os.path.samefile(p,target) or p.read_bytes()==target.read_bytes(),str(target)
   keep(target)
   if ext=='.log.gz':
    try:
     with gzip.open(p,'rb') as f:
      while f.read(1024*1024):pass
    except Exception as e:issues.append(dict(kind=kind,file=p.name,error=str(e)))
request=V/'app-requests'/app;request.mkdir(parents=True,exist_ok=True);(request/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in rows))
out=R/'apps'/app;out.mkdir(parents=True,exist_ok=True)
subprocess.run(['python3','kprog/verify/groups.py',str(request),str(V/'verdicts-head'),str(out),str(V/'gen-head')],check=True,stdin=subprocess.DEVNULL)
shutil.copyfile(request/'requests.tsv',out/'requests.tsv');(out/'control.tsv').write_text('\n'.join(control)+'\n')
image=Path('/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image');assert hashlib.md5(image.read_bytes()).hexdigest()=='065adde5e59bd2c7e5849a33265ac514'
j=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),application=app,source_identity_reference_commit='d046ba65a7b1635b662806e5da7563f742a91f26',generation_receipt_commit='d1bc7ed2d6de556bfcc18290b39d026fece58e32',requests=len(rows),with_P=len(eligible),no_P=len(rows)-len(eligible),counts=counts,control_mismatches=mismatches,log_readability=issues,verification_kernel_md5='065adde5e59bd2c7e5849a33265ac514',verify_b_sha256=hashlib.sha256((V/'bin/verify-b').read_bytes()).hexdigest(),control_verify_guest_revision='444e260b4c',head_verify_guest_revisions=tool_counts)
(out/'summary.json').write_text(json.dumps(j,indent=2)+'\n')
(out/'README.md').write_text(f'# {app}: arm64 per-program verification\n\nCheck 6: {counts["check6_accepted"]}/{len(eligible)} accepted. Recorded-B control: {counts["control_accepted"]}/{len(eligible)}. Generated B at `d046ba65a7`: {counts["head_accepted"]}/{len(eligible)}. The request set has {len(rows)-len(eligible)} additional requests with no recorded P.\n\n{counts["control_matches"]}/{len(eligible)} recorded-B control verdicts match check 6. `control.tsv` preserves each comparison. `summary.json` records mismatches, tool revisions, kernel and loader digests, and log readability. Input and B digests are in generation receipt `d1bc7ed2d6de`.\n\nEach request with P has a separate stock-verifier load in an arm64 guest of the kprog kernel. `verdicts.tsv` and `groups.md` contain generated-B verdicts and refusal groups. Raw verdict JSON and compressed logs are in `../../head/raw` and `../../control/raw`.\n')
for p in out.iterdir():
 if p.is_file():keep(p)
(V/('baseline-'+app+'-files.txt')).write_text('\n'.join(paths)+'\n')
print(json.dumps(j),flush=True)
