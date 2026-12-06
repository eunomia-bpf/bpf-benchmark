from pathlib import Path
import collections,datetime,gzip,json,os,re,signal,subprocess,time,traceback
R=Path('/workspaces/kprog-raw/arange128')
try:
 while not (R/'arange128-diagnostic-result.tar.gz').exists():time.sleep(5)
 subprocess.run(['python3',str(R/'analyze.py')],check=True,stdin=subprocess.DEVNULL)
 h=json.loads((R/'histogram.json').read_text());selected=sorted(set([x['B'] for x in h['top']]+[15505,15515,15521]))
 subprocess.run(['python3',str(R/'map_b.py'),*map(str,selected)],check=True,stdin=subprocess.DEVNULL)
 mappings={x['B']:x for x in json.loads((R/'source-map.json').read_text())}
 ident=json.loads((R/'diagnostic/identity.json').read_text());old=json.loads(Path('/workspaces/kprog-raw/arange127/results/arange127-001/arange127-001-spark-identity.json').read_text())
 checks={k:ident[k]==old[v] for k,v in [('Image_sha256','image_sha256'),('verify_b_sha256','verify_b_sha256'),('verify_guest_sha256','verify_guest_sha256')]}
 assert all(checks.values()),checks
 pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
 detailed={n:{'visits':0,'states':collections.Counter(),'values':collections.defaultdict(collections.Counter)} for n in range(15495,15529)}
 verdict_lines=[];last_instruction=None
 with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if m:
    last_instruction=int(m[1]);n=last_instruction
    if n in detailed:
     x=detailed[n];x['visits']+=1;state=line.split(';',1)[1].strip() if ';' in line else '';x['states'][state]+=1
     matches=list(tokens.finditer(state))
     for i,t in enumerate(matches):x['values'][t[1]][state[t.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()]+=1
   if 'processed ' in line or 'program is too large' in line.lower() or 'verification time ' in line:verdict_lines.append({'text':line.strip(),'last_instruction':last_instruction})
 details=[]
 for n,x in detailed.items():
  if x['visits']:details.append({'B':n,'visits':x['visits'],'distinct_inline_states':len(x['states']),'register_value_counts':{k:dict(v) for k,v in x['values'].items()}})
 summary={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate':'c94fccd758e8149a3f23c9a928313310d4e8bdbb','diagnostic_only':True,'identity_checks':checks,'captured_instruction_visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'target_window':details,'hotspots':[{'B':x['B'],'visits':x['visits'],'instruction':x['instruction'],'differing':x['differing'],'source':mappings[x['B']]} for x in h['top']],'capture_statistics_lines':verdict_lines,'indexed_verdicts_unchanged':True}
 (R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 logs=[p for p in (R/'diagnostic').glob('*.log.gz') if p.name!='full-state.log.gz']
 with (R/'vlog.tsv').open('w') as f:
  subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],check=True,stdin=subprocess.DEVNULL,stdout=f)
 (R/'analysis.done').write_text(summary['finished_utc']+'\n')
 os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
 print('diagnostic analysis complete; transfer server stopped',flush=True)
except Exception:
 (R/'analysis.failed').write_text(traceback.format_exc());raise
