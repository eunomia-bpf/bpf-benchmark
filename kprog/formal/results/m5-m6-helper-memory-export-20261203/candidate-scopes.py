from pathlib import Path
import re,json,hashlib
F=Path('/workspaces/repository/kprog/formal');base=F/'KProgFormal/ClightRefinement';rows=[]
for p in sorted(base.glob('*.lean')):
 text=p.read_text()
 # Candidate statements mention both the mature step and a Clight transition
 # in their public signature; these are inventory candidates, not proof counts.
 starts=list(re.finditer(r'(?m)^(?:private\s+)?theorem\s+([^\s:(]+)',text))
 for i,m in enumerate(starts):
  stop=starts[i+1].start() if i+1<len(starts) else len(text)
  decl=text[m.start():stop];end=decl.find(':= by')
  if end<0:continue
  signature=decl[:end]
  if not re.search(r'Reference\.(?:X86|AArch64)\.step|Native\.reference_step',signature):continue
  clight=bool(re.search(r'InternalRun|CC\.Star|CC\.Step2|CC\.Callstate|CC\.State|CC\.step',signature))
  rows.append(dict(file=str(p.relative_to(F)),declaration=m[1],line=text.count('\n',0,m.start())+1,clight_transition_in_signature=clight,signature=signature,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
D=Path('/workspaces/kprog-raw/formal73');(D/'mature-step-candidate-scopes.json').write_text(json.dumps(dict(basis='Source-signature candidates; not a completed-operation or current-kernel compilation census.',candidates=rows),indent=2)+'\n')
print('native-step signatures',len(rows),'with Clight transition',sum(r['clight_transition_in_signature'] for r in rows))
for r in rows:
 if r['clight_transition_in_signature']:print(r['file'],r['declaration'],r['line'])
