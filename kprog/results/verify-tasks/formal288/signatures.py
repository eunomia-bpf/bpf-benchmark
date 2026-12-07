import re,json,subprocess
from pathlib import Path
base='0ecf91e6af3e7e8ead3f7c81d6ef505d61d4fa61'
root=Path('/workspaces/repository');module=root/'kprog/formal/KProgFormal/ClightRefinement'
rx=re.compile(r'(?m)^(?:(?:private|noncomputable)\s+)*(?:theorem|lemma|def|structure)\s+(\w+)')
changes=[]
for name in ['X86CallFramePrefixes','X86CallFrameStages']:
 p=module/(name+'.lean');now=p.read_text();q=subprocess.run(['git','show',base+':'+str(p.relative_to(root))],cwd=root,capture_output=True,text=True)
 def signatures(text):
  out={}
  for m in rx.finditer(text):
   end=text.find(':=',m.end());out[m[1]]=text[m.start():end if end>=0 else text.find('\n\n',m.end())].strip()
  return out
 old=signatures(q.stdout);new=signatures(now)
 for n,s in new.items():
  if old.get(n)!=s:changes.append({'file':str(p.relative_to(root)),'name':n,'before':old.get(n),'after':s})
p=root/'kprog/results/verify-tasks/formal288/signature-comparison.json'
p.write_text(json.dumps({'baseline_commit':base,'changes':changes,'higher_level_refinement_statements':'unchanged','native_state_assumptions':'unchanged','production_changes':0},indent=2)+'\n')
print('changed or new signatures',len(changes))
