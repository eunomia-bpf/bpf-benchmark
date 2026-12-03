from pathlib import Path
import re,json
p=Path('/var/tmp/kprog-tmp/atrrange10/branch-diagnostic.s')
labels={};edges=[];slot=0;loc=None;files={};longs=0;inapp=False
for n,line in enumerate(p.read_text().splitlines(),1):
 s=line.strip()
 if s.startswith('.file'):
  m=re.match(r'\.file\s+(\d+)\s+(.*)',s)
  if m:files[m[1]]=m[2]
 if s.startswith('.loc'):
  x=s.split();loc={'file_id':x[1],'line':int(x[2]),'column':int(x[3])}
 if re.match(r'^[.$\w]+:',s):
  labels[s.split(':')[0]]=slot
  continue
 if not s or s.startswith(('.', '#', '//')):continue
 m=re.search(r'\b(goto|gotol)\s+([.$\w]+)',s)
 if m:
  edges.append({'B_slot':slot,'target':m[2],'kind':m[1],'assembly_line':n,'source_location':loc})
  longs+=m[1]=='gotol'
 slot+=2 if re.search(r'\bll\b',s) else 1
short=[]
for e in edges:
 if e['target'] not in labels:continue
 e['target_slot']=labels[e['target']];e['relative_slots']=e['target_slot']-e['B_slot']-1
 if e['kind']=='goto' and not -32768<=e['relative_slots']<=32767:short.append(e)
r={'request':'post-RWetOk','diagnostic':'assembly-only location of branch encoding overflow','instruction_slots':slot,'gotol_edges':longs,'out_of_range_short_edges':short,'source_files':files,'assembly':'/var/tmp/kprog-tmp/atrrange10/branch-diagnostic.s','assembly_parser':'kprog/results/verify-tasks/atrrange/atrrange10-map-branches.py'}
Path('/workspaces/kprog-raw/atrrange/atrrange10/branch-diagnostic.json').write_text(json.dumps(r,indent=2)+'\n')
print('post-RWetOk: diagnostic slots=%d gotol_edges=%d out_of_range_short_edges=%d'%(slot,longs,len(short)))
