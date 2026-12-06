from pathlib import Path
import collections,csv,datetime,hashlib,json,re,shutil,struct,subprocess
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/kprog-raw/aframe175')
PREV=Path('/workspaces/kprog-raw/aframe167')
DEST=Path('/workspaces/repository/kprog/results/verify-tasks/aframe175')
DEST.mkdir(parents=True,exist_ok=True)

def mapping(path, index):
    if index == 'B-':
        return dict(P=None, reason='accepted')
    insn = int(index[1:])
    with Path(path).open('rb') as f:
        elf = ELFFile(f)
        sections = [s for s in elf.iter_sections() if s['sh_flags'] & 4 and s['sh_size']]
        entry = next(s for s in sections if s.name != '.text')
        if insn * 8 < entry['sh_size']:
            section, offset = entry.name, insn * 8
        else:
            section, offset = '.text', insn * 8 - entry['sh_size']
        bt = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', bt)
        strings = bt[h[3] + h[6]:h[3] + h[6] + h[7]]
        def string(off):
            return strings[off:strings.index(b'\0', off)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        data = ext[h[3] + h[6]:h[3] + h[6] + h[7]]
        size = struct.unpack_from('<I', data)[0]
        pos, candidates = 4, []
        while pos < len(data):
            name, count = struct.unpack_from('<II', data, pos)
            pos += 8
            for _ in range(count):
                at, filename, line, col = struct.unpack_from('<IIII', data, pos)
                pos += size
                if string(name) == section and at <= offset:
                    candidates.append(dict(offset=at, file=string(filename),
                                           code=string(line), line=col >> 10))
        if not candidates:
            return dict(P=None, section=section, reason='no preceding BTF line')
        exact = max(candidates, key=lambda v: v['offset'])
        native_lines = [v for v in candidates if v['file'].endswith('trusted_arm64.bpf.c')]
        chosen = max(native_lines, key=lambda v: v['offset']) if native_lines else exact
        labels = []
        for cu in elf.get_dwarf_info().iter_CUs():
            for die in cu.iter_DIEs():
                if die.tag != 'DW_TAG_label':
                    continue
                a = die.attributes
                name = a.get('DW_AT_name')
                line = a.get('DW_AT_decl_line')
                if name and line and name.value.startswith(b'arm64_l_'):
                    labels.append((line.value, name.value.decode()))
        preceding = [x for x in labels if x[0] <= chosen['line']]
        label = max(preceding) if preceding else None
        return dict(P='0x' + label[1].removeprefix('arm64_l_') if label else None,
                    section=section, section_instruction=offset // 8,
                    BTF=exact, native_BTF=chosen,
                    label_line=label[0] if label else None,
                    line_distance=chosen['line'] - label[0] if label else None,
                    method='BTF instruction source line followed by preceding DWARF native label')

def run(args):
    return subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True).stdout

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()

records=json.loads((PREV/'records.json').read_text())
before=json.loads((PREV/'before.json').read_text())
jobs=json.loads((PREV/'jobs.json').read_text())
source=(PREV/'source-commit.txt').read_text().strip()
verify=(PREV/'verify-commit.txt').read_text().strip()
assert set(records)==set(before['selected']) and len(records)==24
assert (PREV/'generate.rc').read_text().strip()=='0'
assert (PREV/'driver.done').read_text().strip()=='complete'
assert all(x['collected'] for x in jobs) and len(jobs)==2
assert not (PREV/'pipeline-error.txt').exists()
for commit in [source,verify]:
    run(['git','-C','/workspaces/repository','merge-base','--is-ancestor',commit,'master'])
actual={x['log']:x['request'] for x in records.values() if x['mode']=='one-changed-B-load'}
logs=list(dict.fromkeys(x['log'] for x in records.values()))
summaries={}
all_vlogs=run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*logs])
(DEST/'vlog.tsv').write_text(all_vlogs)
(DEST/'first-loads.vlog.tsv').write_text('\n'.join(line for line in all_vlogs.splitlines() if line.split('\t')[0] in actual)+'\n')
for line in all_vlogs.splitlines():
    f=line.split('\t');assert len(f)==6
    summaries[f[0]]=dict(verdict=f[1],B=f[2],message=f[3],processed=int(f[4].removeprefix('processed=')),stack=f[5].removeprefix('stack='))
evidence=[];generations=[];lookups={}
for key in before['selected']:
    x=records[key];row=before['requests'][key].split('\t');obj=Path(x['B']);g=json.loads(Path(x['generation']).read_text())
    assert g['status']=='generated' and g['source_commit']==source and g['source_commit_end']==source
    assert g['source_diff']==g['source_diff_end']==''
    assert sha(obj)==x['B_sha256']
    context=PREV/'contexts'/(key+'.json')
    indexed=json.loads(run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(obj),str(context)]))
    assert indexed['match'] and indexed['key']==x['index']['key'] and indexed['verdict']==x['status']=='refused'
    assert indexed['B_digest']==x['index']['B_digest']
    assert indexed['matching_loads']==1
    lookups[key]={k:indexed[k] for k in ['key','B_digest','context_digest','verdict','log','object','request','task','matching_loads']}
    sm=summaries[x['log']];assert sm['verdict']==x['status']
    m=mapping(str(obj),sm['B'])
    assert m['P'],key
    proof=obj.with_name('trusted_arm64.proof.o');at=int(m['P'],16)
    dis=run(['/usr/bin/llvm-objdump-18','-d','--start-address='+hex(at),'--stop-address='+hex(at+4),str(proof)])
    m['native_instruction']=[line.strip() for line in dis.splitlines() if re.match(r'\s*[0-9a-f]+:',line)]
    assert len(m['native_instruction'])==1,key
    m['native_proof']=str(proof);m['native_proof_sha256']=sha(proof)
    if x['mode']=='one-changed-B-load':
        assert x['claim_rc']==1 and x['log'] in actual and indexed['task']=='aframe167'
    else:
        assert x['claim_rc']==0 and x['mode']=='retained-index'
    route='agenerr' if 'Processed' in sm['message'] else 'arange'
    evidence.append(dict(request=key,application=row[1],entry=row[3],status=x['status'],source_commit=source,verify_commit=verify,B=str(obj),B_sha256=x['B_sha256'],B_digest=indexed['B_digest'],context=str(context),context_sha256=sha(context),log=x['log'],log_sha256=sha(x['log']),mode=x['mode'],claim_rc=x['claim_rc'],actual_load_request=x['index']['request'],actual_load_task=x['index']['task'],P_input=row[4],P_metadata=row[5],P_input_sha256=sha(row[4]),comparison=x['comparison'],comparison_method=x.get('comparison_method','bsame.py'),summary=sm,mapping=m,next_step=route))
    generations.append(dict(request=key,application=row[1],status=g['status'],seconds=g['seconds'],source_commit=g['source_commit'],source_commit_end=g['source_commit_end'],source_diff=g['source_diff'],gen_json=x['generation']))
(DEST/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
(DEST/'index-lookups.json').write_text(json.dumps(lookups,indent=2)+'\n')
(DEST/'generations.json').write_text(json.dumps(generations,indent=2)+'\n')
with (DEST/'first-refusals.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t');w.writerow(['request','application','B_instruction','P_region','line_distance','processed','stack','next_step','mode','actual_load_request','message','B','log'])
    for x in evidence:
        m=x['mapping'];sm=x['summary'];w.writerow([x['request'],x['application'],sm['B'],m['P'],m['line_distance'],sm['processed'],sm['stack'],x['next_step'],x['mode'],x['actual_load_request'],sm['message'],x['B'],x['log']])
rows={k:v.split('\t') for k,v in before['requests'].items()}
initial=set(before['retained_acceptances']);carried=initial|set(before['carried_acceptances']);after=carried|{k for k,v in records.items() if v['status']=='accepted'}
counts=[]
for app in sorted({r[1] for r in rows.values()}):
    keys={k for k,r in rows.items() if r[1]==app};counts.append(dict(application=app,aframe161_before_accepted=len(keys&initial),task_start_accepted=len(keys&carried),after_accepted=len(keys&after),total=len(keys)))
counts.append(dict(application='all',aframe161_before_accepted=len(initial),task_start_accepted=len(carried),after_accepted=len(after),total=len(rows)))
with (DEST/'counts.tsv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(counts[0]),delimiter='\t');w.writeheader();w.writerows(counts)
with (DEST/'request-sets.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t');w.writerow(['request','application','aframe161_before_accepted','task_start_accepted','after_accepted','in_cohort'])
    for k,row in sorted(rows.items()):w.writerow([k,row[1],int(k in initial),int(k in carried),int(k in after),int(k in records)])
snapshot=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=source,verify_commit=verify,previous_receipt='e493f984e4',generation_rc=0,completed_generations=len(generations),completed_jobs=len(jobs),cohort_statuses=dict(collections.Counter(x['status'] for x in records.values())),modes=dict(collections.Counter(x['mode'] for x in records.values())),unique_logs=len(logs),first_loads=len(actual),mapped_refusals=len(evidence),new_generations=0,new_loads=0,new_claims=0,production_changes=0,counts=counts,routes=dict(collections.Counter(x['next_step'] for x in evidence)),instructions=dict(collections.Counter(x['summary']['B'] for x in evidence)))
(DEST/'snapshot.json').write_text(json.dumps(snapshot,indent=2)+'\n')
(DEST/'input-checksums.tsv').write_text('')
for name in ['records.json','before.json','jobs.json','generate.rc','driver.log','driver.done','worktree-removed.txt']:
    p=PREV/name
    (DEST/'input-checksums.tsv').open('a').write(sha(p)+'\t'+str(p)+'\n')
shutil.copyfile(__file__,DEST/'summarize.py')
print('complete',len(generations),'generations;',len(actual),'first loads;',len(evidence),'refusals mapped')
print('instructions',snapshot['instructions']);print('routes',snapshot['routes']);print('counts',len(initial),len(carried),len(after),len(rows))
