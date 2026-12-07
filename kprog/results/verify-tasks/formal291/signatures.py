import re,json,subprocess
from pathlib import Path
base=Path('/workspaces/kprog-raw/formal291/base.txt').read_text().strip()
root=Path('/workspaces/repository');module=root/'kprog/formal/KProgFormal/ClightRefinement'
rx=re.compile(r'(?m)^(?:(?:private|noncomputable)\s+)*(?:theorem|lemma|def|structure)\s+(\w+)')
changes=[]
for name in ['X86ProducerGprLayout','X86ProducerGprAddress']:
 p=module/(name+'.lean');now=p.read_text();q=subprocess.run(['git','show',base+':'+str(p.relative_to(root))],cwd=root,capture_output=True,text=True)
 def signatures(text):
  out={}
  for m in rx.finditer(text):
   end=text.find(':=',m.end());out[m[1]]=text[m.start():end if end>=0 else text.find('\n\n',m.end())].strip()
  return out
 old=signatures(q.stdout);new=signatures(now)
 for n,s in {**{n:None for n in old},**new}.items():
  if old.get(n)!=s:changes.append({'file':str(p.relative_to(root)),'name':n,'before':old.get(n),'after':s})
p=root/'kprog/results/verify-tasks/formal291/signature-comparison.json'
p.write_text(json.dumps({'baseline_commit':base,'changes':changes,'higher_level_refinement_statements':'unchanged','native_state_assumptions':'unchanged','production_changes':0},indent=2)+'\n')
print('changed or new signatures',len(changes))

j=json.loads(p.read_text())
j['definition_changes']=[{'file':'kprog/formal/KProgFormal/ClightRefinement/X86ProducerGprLayout.lean','name':'namedRecord','before_lookup':'ge.genv_cenv.get X86_program_profile_bpf.__3130','after_lookup':'ge.genv_cenv.get X86_program_profile_bpf.__3131'}, {'file':'kprog/formal/KProgFormal/ClightRefinement/X86ProducerGprAddress.lean','name':'namedType','before_value':'.Tstruct X86_program_profile_bpf.__3130 CC.noattr','after_value':'.Tstruct X86_program_profile_bpf.__3131 CC.noattr'}]
j['unchanged_theorem_statements']=['X86ProducerGprLayout.field_offsets','X86ProducerGprLayout.nested_offsets','X86ProducerGprAddress.pointer_address','X86ProducerGprAddress.tag_address','X86ProducerGprAddress.array_tag_address','X86ProducerGprAddress.source_destination','X86ProducerGprAddress.source_tag']
p.write_text(json.dumps(j,indent=2)+'\n')
