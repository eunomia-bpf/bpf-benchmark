"""Review eBPF controls and retained Tetragon map configuration for the coordinator."""
from pathlib import Path
import collections
import datetime
import json
import os
import re
import resource
import struct
import subprocess
import tarfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def aggregate(case,phase):
    result={}
    for row in case['phases'][phase]['rows']:
        original=row['installation']['original'] if phase=='post_rejit' else None
        key=(row['type'],original['name'] if original else row['name'],original['xlated_bytes'] if original else row['bytes_xlated'])
        g=result.setdefault(key,dict(ids=[],tags=set(),calls=0,time_ns=0,jited_bytes=set()))
        g['ids'].append(row['id']);g['calls']+=row['run_cnt_delta'];g['time_ns']+=row['run_time_ns_delta'];g['jited_bytes'].add(row['bytes_jited'])
        if original:
            g['tags'].add(original['tag'])
    for g in result.values():
        g['ns_per_call']=g['time_ns']/g['calls'] if g['calls'] else None
        g['tags']=sorted(g['tags']);g['jited_bytes']=sorted(g['jited_bytes'])
    return result


def quotient(a,b):
    return a/b if a is not None and b else None


def main():
    os.sched_setaffinity(0,{16,18});resource.setrlimit(resource.RLIMIT_AS,(48*1024**3,48*1024**3))
    source=json.loads((HERE/'comparison.json').read_text());apps={}
    for app,cases in source['apps'].items():
        phases={side:{phase:aggregate(cases[side],phase) for phase in ['baseline','post_rejit']} for side in ['run8','run9']}
        keys=sorted(set().union(*(p.keys() for c in phases.values() for p in c.values())))
        rows=[]
        for key in keys:
            row=dict(key=list(key),earlier={phase:phases['run8'][phase].get(key) for phase in ['baseline','post_rejit']},later={phase:phases['run9'][phase].get(key) for phase in ['baseline','post_rejit']})
            growth={phase:quotient((row['later'][phase] or {}).get('ns_per_call'),(row['earlier'][phase] or {}).get('ns_per_call')) for phase in ['baseline','post_rejit']}
            row.update(growth=growth,native_growth_over_ebpf_growth=quotient(growth['post_rejit'],growth['baseline']))
            rows.append(row)
        apps[app]=dict(groups=rows,whole_app={side:{phase:cases[side]['phases'][phase]['ns_per_call'] for phase in ['baseline','post_rejit']} for side in ['run8','run9']})
    layout_cmd=['pahole','-C','event_config',str(ROOT/'vendor/build/x86/tetragon/bpf_alignchecker.o')]
    layout=subprocess.run(layout_cmd,text=True,capture_output=True)
    (HERE/'control-event-config-layout.stdout').write_text(layout.stdout);(HERE/'control-event-config-layout.stderr').write_text(layout.stderr);layout.check_returncode()
    field=re.search(r'policy_id;\s*/\*\s*(\d+)\s+(\d+)',layout.stdout);assert field and int(field[2])==4
    offset=int(field[1])
    manifest_path=ROOT/'kprog/results/core-header-route-20261128/x86-check-x86-regression-diagnostics-20261129-archive.json'
    manifest=json.loads(manifest_path.read_text());wanted={r['name'] for r in manifest['members'] if '/x86_kvm_corpus_20261129_055044_393161/' in r['name'] and r['name'].endswith('/maps/snapshot.json')}
    cat=subprocess.Popen(['cat',*[str(manifest_path.parent/p['name']) for p in manifest['parts']]],stdout=subprocess.PIPE)
    with (HERE/'control-archive.stderr').open('wb') as error:
        decode=subprocess.Popen(['zstd','-dc'],stdin=cat.stdout,stdout=subprocess.PIPE,stderr=error);cat.stdout.close();snapshots=[]
        with tarfile.open(fileobj=decode.stdout,mode='r|') as archive:
            for member in archive:
                if member.name not in wanted:
                    continue
                data=json.loads(archive.extractfile(member).read());configs=[]
                for m in data['maps']:
                    if m['name']!='config_map' or m['value_size']!=736:
                        continue
                    row={k:m[k] for k in ['id','name','type','key_size','value_size','max_entries','flags']};row['queries']=[]
                    for q in m['queries']:
                        entry={k:q[k] for k in ['key','returncode','errno']}
                        if q['returncode']==0:
                            raw=bytes.fromhex(q['value']);entry.update(func_id=struct.unpack_from('<I',raw,0)[0],policy_id=struct.unpack_from('<I',raw,offset)[0],flags=struct.unpack_from('<I',raw,offset+4)[0])
                        row['queries'].append(entry)
                    configs.append(row)
                snapshots.append(dict(member=member.name,uptime=data['uptime'],stress_pids=data['stress_pids'],tracepoint_programs=[p for p in data['programs'] if p['name']=='generic_tracepo'],config_maps=configs,policy_map_metadata=[{k:m[k] for k in ['id','name','type','key_size','value_size','max_entries','flags']} for m in data['maps'] if m['name'].startswith('policy_filter_m')],capture_scope='Original observer retained metadata for every map, first8 entries for selected array/prog-array kinds; hash contents, seeds and chains were not captured.'))
        decode.stdout.close();assert cat.wait()==decode.wait()==0
    assert {x['member'] for x in snapshots}==wanted
    result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),order='Coordinator2026-11-29T06:17Z, eBPF controls and actual captured map work',apps=apps,map_capture=dict(image='518695727325',archive=str(manifest_path),policy_id_offset=offset,layout_command=layout_cmd,snapshots=snapshots),limits=['Baseline groups pair type/truncated name/translated length with native original receipts; baseline tags were not directly captured. All native tag candidates and all zero-count groups remain.','Ratios of changes describe shared versus relative shifts; two aggregate phases cannot identify host variation, common map state or sampling uncertainty separately.','Fresh image518 functional snapshots are a separate execution from both6b88/4ac rotates; captured configuration and lookup activity claims retain that scope.'])
    (HERE/'control-review.json').write_text(json.dumps(result,indent=2)+'\n')
    for app,case in apps.items():
        for row in case['groups']:
            if row['key'][1] in ['generic_tracepo','generic_kprobe_','native_tracer_e'] and any((p or {}).get('calls',0) for s in ['earlier','later'] for p in row[s].values()):
                print(app,row['key'],row['growth'],row['native_growth_over_ebpf_growth'])
    for snapshot in snapshots:
        values=[q['policy_id'] for m in snapshot['config_maps'] for q in m['queries'] if q['returncode']==0]
        print(snapshot['member'], 'configs',len(values),'policy_ids',dict(collections.Counter(values)),'tracepoint_ids',[p['id'] for p in snapshot['tracepoint_programs']])


if __name__=='__main__':
    main()
