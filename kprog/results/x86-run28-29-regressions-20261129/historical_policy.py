"""Review retained policy-map evidence from the two historical x86 images."""
from pathlib import Path
import collections
import datetime
import json
import os
import resource
import struct
import subprocess
import sys
import tarfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
if len(sys.argv)!=2:
    raise SystemExit('usage: historical_policy.py OUTPUT_PREFIX')
PREFIX=sys.argv[1]


def inspect(label,image,parts,predicate):
    cat=subprocess.Popen(['cat',*map(str,parts)],stdout=subprocess.PIPE)
    snapshots=[];members=[]
    with (HERE/(PREFIX+'-'+label+'.stderr')).open('wb') as error:
        decode=subprocess.Popen(['zstd','-dc'],stdin=cat.stdout,stdout=subprocess.PIPE,stderr=error);cat.stdout.close()
        with tarfile.open(fileobj=decode.stdout,mode='r|') as archive:
            for member in archive:
                if not member.isfile() or not predicate(member.name):
                    continue
                data=json.loads(archive.extractfile(member).read());members.append(member.name);configs=[]
                for m in data['maps']:
                    if m['name']!='config_map' or m['value_size']!=736:
                        continue
                    queries=[]
                    for q in m['queries']:
                        r={k:q[k] for k in ['key','returncode','errno']}
                        if q['returncode']==0:
                            value=bytes.fromhex(q['value']);r['policy_id']=struct.unpack_from('<I',value,100)[0]
                        queries.append(r)
                    configs.append(dict(id=m['id'],queries=queries))
                values=[q['policy_id'] for m in configs for q in m['queries'] if 'policy_id' in q]
                snapshots.append(dict(member=member.name,uptime=data['uptime'],stress_pids=data['stress_pids'],map_count=len(data['maps']),config_maps=configs,policy_id_counts=dict(collections.Counter(values)),policy_filter_metadata=[m for m in data['maps'] if m['name'].startswith('policy_filter_m')],hot_tracepoints=[p for p in data['programs'] if p['name']=='generic_tracepo' and p['bytes_jited'] in [13625,13643]],scope='Archive observation, separate from rotate; empty config list denotes missing config evidence.'))
        decode.stdout.close();assert cat.wait()==decode.wait()==0
    return dict(label=label,image=image,parts=list(map(str,parts)),members=members,snapshots=snapshots)


def main():
    os.sched_setaffinity(0,{16,18});resource.setrlimit(resource.RLIMIT_AS,(48*1024**3,48*1024**3))
    old_folder=ROOT/'kprog/results/native-ebpf-alignment-20261128/check-20261128T034810Z'
    old=json.loads((old_folder/'collection-controller.json').read_text())
    old_parts=[ROOT/p['path'] for p in old['parts']]
    earlier=inspect('6b88','6b88c0ba4c22',old_parts,lambda n:'/tetragon__observer/map-observe/' in n and n.endswith('/snapshot.json'))
    later_folder=ROOT/'kprog/results/native-local-data-20261128/retry-closed'
    run=next(Path(n).parts[2] for n in (later_folder/'archive-files.txt').read_text().splitlines() if n.endswith('/details/apps/tetragon__observer.json'))
    later=inspect('4ac','4ac11a36f634',sorted(later_folder.glob('check.tar.zst.part-*')),lambda n:'/'+run+'/' in n and n.endswith('/maps/snapshot.json'))
    report=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),captures=[earlier,later],limits=['Historical functional observations are separate executions from the measured rotates.','Policy field offset100/size4 follows canonical event_config layout, retained in the control review.','These readers report exactly what map observers retained; hash contents, seeds, bucket chains and query keys require their own capture.','Static policy-id branch implications are separate from directly measured helper-call counts or lookup latency.'])
    (HERE/(PREFIX+'-review.json')).write_text(json.dumps(report,indent=2)+'\n')
    for capture in report['captures']:
        values=collections.Counter()
        for snapshot in capture['snapshots']:
            values.update({int(k):v for k,v in snapshot['policy_id_counts'].items()})
        print(capture['label'],'snapshots',len(capture['snapshots']),'with configs',sum(bool(s['config_maps']) for s in capture['snapshots']),'policy values',dict(values),'hot program samples',sum(bool(s['hot_tracepoints']) for s in capture['snapshots']))


if __name__=='__main__':
    main()
