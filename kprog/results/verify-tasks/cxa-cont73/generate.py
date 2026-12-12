"""Generate and measure remaining argument-filter requests with one worker."""
from pathlib import Path
import csv,json,subprocess,sys
R=Path('/workspaces/kprog-raw/cxa-arg72')
frames=[]
for row in csv.reader((R/'requests.tsv').open(),delimiter='\t'):
 key=row[0]+'-'+row[2]
 with Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open() as stream:
  retained=any(x['request']==key and x['verdict']=='accepted' for x in csv.DictReader(stream,delimiter='\t'))
 if retained:
  with (R/'progress.jsonl').open('a') as stream:stream.write(json.dumps(dict(stage='retained acceptance; no generation',request=key))+'\n')
  continue
 req=R/(row[2]+'.generate.tsv');req.write_text('\t'.join(row)+'\n')
 subprocess.run([sys.executable,str(R/'generate-one.py'),str(req)],stdin=subprocess.DEVNULL,check=True)
 subprocess.run([sys.executable,str(R/'measure-one.py'),str(req)],stdin=subprocess.DEVNULL,check=True)
 frame=json.loads((R/(key+'.frame.json')).read_text());frames.append(frame)
 (R/'frames.json').write_text(json.dumps(frames,indent=2)+'\n')
 with (R/'progress.jsonl').open('a') as stream:stream.write(json.dumps(dict(stage='generated and measured',**frame))+'\n')
(R/'generation.done').write_text('completed remaining requests\n')
