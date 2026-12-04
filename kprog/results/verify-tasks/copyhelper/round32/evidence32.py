from pathlib import Path
import gzip,json,re,subprocess
R=Path('/workspaces/kprog-raw/copyhelper32');records=json.loads((R/'candidate32-comparisons.json').read_text());out=[];mapping=[]
for x in records:
 lines=gzip.open(x['log'],'rt',errors='replace').read().splitlines()
 reason=next(i for i,l in enumerate(lines) if 'Processed 16777217' in l)
 ins=next(re.match(r'\s*(\d+):',l).group(1) for l in reversed(lines[:reason]) if re.match(r'\s*\d+:',l))
 proc=re.search(r'Processed (\d+)',lines[reason]).group(1);stack=next((re.search(r'stack depth (\d+)',l).group(1) for l in lines[reason:] if 'stack depth ' in l),'')
 ev=dict(post=x['post'],B=x['B'],source_commit=x['source_commit'],log=x['log'],refusing_B='B'+ins,reason=lines[reason],processed=proc,stack=stack,excerpt=lines[max(0,reason-7):reason+4])
 out.append(ev)
 addr=int(ins)*8
 p=subprocess.check_output(['llvm-objdump-18','-dl','--start-address='+str(addr-24),'--stop-address='+str(addr+32),x['B']],text=True)
 mapping.append(x['post']+'\n'+p)
 ev['source_line']=int(re.findall(r'; (?:[^\n]*\.c):(\d+)',p)[-1])
 source=[l for l in p.splitlines() if l.startswith('; ') and ('.h:' in l or '.c:' in l)]
 print(x['post'],'B'+ins, 'source',source[-1] if source else '?')
(R/'instruction32-mapping.txt').write_text('\n\n'.join(mapping))
(R/'evidence32.json').write_text(json.dumps(out,indent=2)+'\n')
