import gzip,re,json,hashlib
from pathlib import Path
out=Path('/workspaces/kprog-raw/xfacomplex7')
reports=[]
for rid,outer,inner in [('post-0s9h2j',5437,5461),('post-5K7kE9',5463,5487)]:
 p=Path('/workspaces/kprog-raw/xfacomplex6/verdicts16g')/('x86_kvm_corpus_20261201_164031_677736-'+rid+'.log.gz')
 active={outer:[],inner:[]}; recent=[]
 with gzip.open(p,'rt',errors='replace') as f:
  for lineno,line in enumerate(f,1):
   m=re.match(r'(\d+):.*call bpf_iter_num_next.*state=active',line)
   if m and int(m[1]) in active:
    a=active[int(m[1])];a.append((lineno,line.rstrip()));del a[:-2]
   n=re.match(r'(\d+):',line)
   if n and inner-8<=int(n[1])<=inner+9:
    recent.append((lineno,line.rstrip()));del recent[:-70]
 def fields(line):
  line=line.split(': R0=',1)[1]
  parts=re.split(r' (?=(?:R\d+|fp-\d+)=|refs=)', 'R0='+line)
  return {x.split('=',1)[0]:x.split('=',1)[1] for x in parts}
 report={'request_id':rid,'log_path':str(p),'log_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'checkpoints':{}}
 for pc,states in active.items():
  if len(states)<2:
   report['checkpoints'][str(pc)]={'active_state_samples':len(states)}
   continue
  a,b=[fields(x[1]) for x in states]
  diff={k:[a.get(k),b.get(k)] for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)}
  report['checkpoints'][str(pc)]={'lines':[x[0] for x in states],'different_fields':diff}
  (out/(rid+'-B'+str(pc)+'-states.txt')).write_text('\n'.join(str(n)+': '+s for n,s in states)+'\n')
 (out/(rid+'-increment-window.txt')).write_text('\n'.join(str(n)+': '+s for n,s in recent)+'\n')
 (out/(rid+'-state-diff.json')).write_text(json.dumps(report,indent=2)+'\n')
 reports.append(report)
 print(rid,json.dumps(report['checkpoints'],indent=2))
 print('\n'.join(s for _,s in recent[-16:]))
(out/'diagnosis.json').write_text(json.dumps(reports,indent=2)+'\n')
