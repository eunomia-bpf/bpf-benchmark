from pathlib import Path
import collections,datetime,gzip,hashlib,json,os,shutil,subprocess
V=Path('/workspaces/kprog-raw/verify-arm64-20261202');R=Path('kprog/results/verify-baseline-arm64-20261202');R.mkdir(exist_ok=True)
rows=[l.split('\t') for l in (V/'requests.tsv').read_text().splitlines()];eligible=[r for r in rows if r[3]]
starts=[j for line in (V/'arm64-baseline-load-receipts.jsonl').read_text().splitlines() if (j:=json.loads(line))['event']=='start'];loads={k:j for j in starts for k in j['keys']}
initial=json.loads((V/'arm64-baseline-entry-counts.json').read_text());apps={};mismatches=[];identities=[]
cols=['app','requests','with_P','no_P','check6_accepted','control_accepted','control_matches','entry_head_loaded','entry_head_accepted','head_accepted','head_refused'];table=['\t'.join(cols)]
for app in ['bcc','cilium','katran','otel','tetragon','tracee']:
 rs=[r for r in rows if r[1]==app];c=collections.Counter()
 for r in rs:
  c['requests']+=1
  if not r[3]:c['no_P']+=1;continue
  key=r[0]+'-'+r[2];a=json.loads((V/'verdicts-control'/(key+'.json')).read_text());b=json.loads((V/'verdicts-head'/(key+'.json')).read_text())
  assert a['status'] in ['accepted','refused'] and b['status'] in ['accepted','refused']
  c['with_P']+=1;c['check6_accepted']+=r[6]=='1';c['control_accepted']+=a['status']=='accepted';c['head_accepted']+=b['status']=='accepted';c['head_refused']+=b['status']=='refused';match=(a['status']=='accepted')==(r[6]=='1');c['control_matches']+=match
  if not match:mismatches.append(dict(key=key,app=app,entry=r[3],check6_accepted=r[6]=='1',control_status=a['status']))
  ids=dict(key=key,app=app,control_verify_guest_revision='444e260b4c',head_verify_guest_revision=loads[key]['verify_commit'] if key in loads else '444e260b4c')
  for kind in ['control','head']:
   p=V/('verdicts-'+kind)/(key+'.json');ids[kind+'_json_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
  identities.append(ids)
 c['entry_head_loaded']=sum(initial['apps'][app].values());c['entry_head_accepted']=initial['apps'][app].get('accepted',0);apps[app]=dict(c);table.append('\t'.join([app,*[str(c[x]) for x in cols[1:]]]))
total={x:sum(c.get(x,0) for c in apps.values()) for x in cols[1:]};table.append('\t'.join(['total',*[str(total[x]) for x in cols[1:]]]))
(R/'summary.tsv').write_text('\n'.join(table)+'\n')
control=['run\tapp\tpost\tentry\tcheck6_accepted\tcontrol_status\tmatch']
for app in apps:
 control.extend((R/'apps'/app/'control.tsv').read_text().splitlines()[1:])
(R/'control'/'verdicts.tsv').write_text('\n'.join(control)+'\n')
subprocess.run(['python3','kprog/verify/groups.py',str(V),str(V/'verdicts-head'),str(R/'head'),str(V/'gen-head')],check=True,stdin=subprocess.DEVNULL)
j=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_identity_reference_commit='d046ba65a7b1635b662806e5da7563f742a91f26',generation_receipt_commit='d1bc7ed2d6de556bfcc18290b39d026fece58e32',requests_sha256=hashlib.sha256((V/'requests.tsv').read_bytes()).hexdigest(),apps=apps,total=total,control_mismatches=mismatches,verification_kernel_md5='065adde5e59bd2c7e5849a33265ac514',verify_b_sha256=hashlib.sha256((V/'bin/verify-b').read_bytes()).hexdigest(),head_inherited_loads=len(eligible)-len(loads),head_completion_loads=len(loads))
j['runs']={app:sorted({r[0] for r in rows if r[1]==app}) for app in apps}
(R/'summary.json').write_text(json.dumps(j,indent=2)+'\n')
fix_receipt=Path('kprog/results/verify-fix-20261202/vfarm5/receipt.json');fix_receipt.parent.mkdir(parents=True,exist_ok=True);fix_receipt.write_text(json.dumps(dict(j,baseline_results=str(R)),indent=2)+chr(10))
(R/'load-identities.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in identities))
readme=['# arm64 per-program baseline','',f'Run set: {len(rows)} requests, {len(eligible)} with P, {len(rows)-len(eligible)} with no recorded P. B generation and input digests are recorded in `d1bc7ed2d6de`; source identity reference is `d046ba65a7`.','', '| Application | Check 6 accepted | Recorded B accepted | Generated B accepted | With P | No P |','|---|---:|---:|---:|---:|---:|']
for app,c in apps.items():readme.append(f'| {app} | {c["check6_accepted"]} | {c["control_accepted"]} | {c["head_accepted"]} | {c["with_P"]} | {c.get("no_P",0)} |')
readme.append(f'| total | {total["check6_accepted"]} | {total["control_accepted"]} | {total["head_accepted"]} | {total["with_P"]} | {total["no_P"]} |')
readme.extend(['',f'The recorded-B fidelity control matches {total["control_matches"]}/{total["with_P"]} check 6 verdicts. `control/verdicts.tsv` retains every comparison.'])
for x in mismatches:readme.append(f'`{x["app"]}` `{x["entry"]}` (`{x["key"]}`): check 6 accepted={x["check6_accepted"]}; recorded-B control status={x["control_status"]}.')
readme.extend(['',f'This continuation completed {len(loads)} previously absent generated-B loads. It retained {len(eligible)-len(loads)} existing generated-B verdicts and the inherited control. Each program has its own stock-verifier load on the arm64 kernel. The kernel Image MD5 is `065adde5e59bd2c7e5849a33265ac514`. Guests use lab CPUs 16–19.', '', 'Inherited loads use the arm64 guest implementation from `444e260b4c`; completion loads use the committed revision named in `load-identities.jsonl` and `receipts/load-receipts.jsonl`. The completion used `8991e944c9`, which resolves a missing virtual kernel-version global with libbpf. `summary.tsv` records continuation-entry and completed counts separately.', '', '`apps/` contains per-application verdicts, comparisons, refusal groups and digests. `head/groups.md` groups every generated-B refusal by its verifier error and gives an example program and B instruction. `head/raw/` and `control/raw/` retain verdict JSON and compressed logs, including control logs that fail to decompress.'])
(R/'README.md').write_text('\n'.join(readme)+'\n');shutil.copyfile(V/'requests.tsv',R/'requests.tsv')
receipt=R/'receipts';receipt.mkdir(exist_ok=True)
for source,target in [('arm64-baseline-load-receipts.jsonl','load-receipts.jsonl'),('arm64-baseline-completion.log','completion.log'),('arm64-baseline-entry-counts.json','entry-counts.json'),('arm64-baseline-completion.py','completion.py'),('arm64-baseline-report.py','app-report.py'),('arm64-baseline-total.py','total-report.py'),('control-recovery-0.log','control-recovery.log'),('arm64-verifier-progress.jsonl','verifier-progress.jsonl'),('arm64-verifier-progress.py','verifier-progress.py'),('arm64-verifier-progress-scan.log','verifier-progress-scan.log'),('arm64-verifier-progress-rescan.log','verifier-progress-rescan.log')]:shutil.copyfile(V/source,receipt/target)
guestlogs=receipt/'guest-logs';guestlogs.mkdir(exist_ok=True)
for batch in starts:shutil.copyfile(V/('baseline-completion-'+batch['batch']+'.log'),guestlogs/(batch['batch']+'.log'))
paths=[p for p in R.iterdir() if p.is_file()]+[p for d in [R/'control',R/'head',receipt,guestlogs] for p in d.iterdir() if p.is_file()]+[fix_receipt]
(V/'baseline-total-files.txt').write_text(''.join(str(p)+'\n' for p in paths));print(json.dumps(j),flush=True)
