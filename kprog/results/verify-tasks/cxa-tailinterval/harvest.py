"""Associate a recorded, landed acceptance with its exact native-input twins."""
import csv, json, sys
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
RAW=Path('/workspaces/kprog-raw/cxa-tailinterval')
def main():
    post=sys.argv[1]
    landing=json.loads((RAW/'landing.json').read_text())
    rows=[]
    for name in ('requests.tsv','next-requests.tsv'):rows.extend(csv.reader((RAW/name).open(),delimiter='\t'))
    row=next(r for r in rows if r[2]==post);key=row[0]+'-'+row[2]
    directory=RAW/'gen'/key;obj=directory/'trusted_arm64.bpf.o'
    context=json.loads((RAW/(key+'.context.json')).read_text());retained=vindex.lookup(obj,context)
    if not retained.get('match') or retained['verdict']!='accepted':raise RuntimeError('The named B has no retained acceptance')
    artifact=json.loads((directory/'artifacts.json').read_text())
    index=list(csv.DictReader(vindex.INDEX.open(),delimiter='\t'))
    cohort=csv.reader(Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(),delimiter='\t')
    associated=[]
    for twin in cohort:
        if twin[3]!=row[3] or Path(twin[4]).read_bytes()!=Path(row[4]).read_bytes() or Path(twin[5]).read_bytes()!=Path(row[5]).read_bytes():continue
        name=twin[0]+'-'+twin[2];prior=[r for r in index if r['request']==name]
        if not prior:associated.append(dict(request=name,status='recorded context absent'));continue
        reference=json.loads(prior[-1]['context'])
        candidate=vindex.request_context(twin,artifact,context['verify_b_sha256'],reference['inner_shapes'],context['globals'])
        if vindex.load_inputs(candidate)!=vindex.load_inputs(context):associated.append(dict(request=name,status='different recorded load inputs'));continue
        observation=vindex.add(obj,candidate,'accepted',retained['log'],'cxa-tailinterval')
        associated.append(dict(request=name,verdict='accepted',observation=observation))
    result=dict(landing=landing,representative=key,records=associated)
    (RAW/(post+'.harvest.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(representative=key,accepted_twins=sum(r.get('verdict')=='accepted' for r in associated))))
if __name__=='__main__':main()
