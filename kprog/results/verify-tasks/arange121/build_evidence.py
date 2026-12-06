from pathlib import Path
import bisect,gzip,hashlib,json,re,shutil,struct,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange120')
D=Path('/workspaces/repository/kprog/results/verify-tasks/arange121');D.mkdir(parents=True,exist_ok=True)
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
line_map=json.loads((R/'generated-line-map.json').read_text())
records=[]
for phase in ['arange120-001','arange120-002']:
    rows=json.loads((R/(phase+'-verdicts.json')).read_text())
    x=next(x for x in rows if 'verdict' in x)
    assert x['verdict']=='refused' and x['index']['added']
    key=x['request'];obj=R/'gen'/key/'trusted_arm64.bpf.o';log=Path(x['log'])
    p=subprocess.run(['python3',str(T/'vlog.py'),str(log)],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
    parts=p.stdout.rstrip().split('\t');assert parts[1]=='refused';endpoint=int(parts[2][1:]);processed=int(next(v for v in parts if v.startswith('processed=')).split('=')[1])
    with gzip.open(log,'rt',errors='replace') as f: text=f.read()
    assert 'program is too large' in text.lower()
    with obj.open('rb') as f:
        e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
        def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
        ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;sections={}
        while pos<end:
            name,num=struct.unpack_from('<II',ext,pos);pos+=8;items=[]
            for _ in range(num):
                off,file,line,loc=struct.unpack_from('<IIII',ext,pos);pos+=size
                items.append(dict(B=off//8,file=st(file),text=st(line),line=loc>>10))
            sections[st(name)]=items
        code=e.get_section_by_name('kprobe/trusted').data()
    items=sections['kprobe/trusted'];at=bisect.bisect_right([v['B'] for v in items],endpoint)-1;btf=items[at];native=line_map[str(btf['line'])]
    assert native['text']==btf['text'].strip()
    lookup=subprocess.run(['python3',str(T/'vindex.py'),'lookup',str(obj),x['context']],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
    indexed=json.loads(lookup.stdout);assert indexed['verdict']=='refused'
    (D/(key+'-index.json')).write_text(json.dumps(indexed,indent=2)+'\n')
    shutil.copy2(log,D/log.name)
    for src,name in [(R/'contexts'/(key+'.json'),key+'-context.json'),(R/'gen'/key/'gen.json',key+'-generation.json'),(R/'results'/phase/(phase+'-spark-identity.json'),phase+'-spark-identity.json')]:shutil.copy2(src,D/name)
    instr=next(l.split(';')[0].strip() for l in text.splitlines() if l.startswith(str(endpoint)+': ('))
    record=dict(request=key,app='tetragon',source_commit=x['source_commit'],generation_source_commit=json.loads((R/'gen'/key/'gen.json').read_text())['source_commit'],verify_commit=x['source_commit'],comparison=x['comparison'],claim_rc=x['claim_rc'],verdict=x['verdict'],processed=processed,first_refusal_B=endpoint,reason='stock checker processing limit',instruction=instr,btf=btf,native=native,source_match=True,instruction_bytes=code[endpoint*8:endpoint*8+8].hex(),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),object=str(obj),log=log.name,index_key=indexed['key'],indexed=True,phase=phase)
    records.append(record)
    print(key,record['verdict'],'processed='+str(processed),'B'+str(endpoint))
(D/'verdicts.json').write_text(json.dumps(records,indent=2)+'\n')
(D/'counts.tsv').write_text('application\taccepted_before\taccepted_after\trequests\ntetragon\t0\t0\t15\ntracee\t0\t0\t6\n')
shutil.copy2(R/'candidate-comparison.json',D/'candidate-comparison.json')
shutil.copy2(R/'requests.tsv',D/'requests.tsv')
(D/'vlog-summary.tsv').write_text('request\tverdict\tprocessed\tfirst_refusal_B\tP\n'+''.join(f"{x['request']}\t{x['verdict']}\t{x['processed']}\t{x['first_refusal_B']}\t{x['native']['P']}\n" for x in records))
