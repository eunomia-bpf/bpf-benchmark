from pathlib import Path
import json,subprocess,re
r=Path('/workspaces/kprog-raw/xlsframe59');key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';log=r/'verdicts'/(key+'.log.gz');p=r/'verdicts'/(key+'.json')
if not p.exists():
 print((r/'load-status.json').read_text());raise SystemExit(0)
j=json.loads(p.read_text());s=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(log)],stdin=subprocess.DEVNULL,text=True);(r/'vlog-summary.tsv').write_text(s)
m=re.search(r'processed=(\d+)',s);b=re.search(r'\tB(\d+)\t',s)
out=dict(request='post-LSEu4v',verdict=j['status'],processed=int(m[1]) if m else None,first_refusal_instruction=int(b[1]) if b else None,comparison=(r/'bsame.log').read_text().strip(),claim_exit=int((r/'claim.exit').read_text()),index_add_exit=int((r/'index-add.exit').read_text()),verify_commit=(r/'verify-commit.txt').read_text().strip(),candidate_commit='b2812cfb46',mir_source_commit='319e44c1fe761d51f2c91a1fc41f5b74979a23fc')
(r/'verdict-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('verdict',j['status'],'processed',out['processed'],'first refusal B'+str(out['first_refusal_instruction']))
subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(r/'direct-byte.bpf.o'),str(r/'context.json')],stdin=subprocess.DEVNULL,stdout=(r/'lookup.json').open('w'),check=True)
