import csv,json,collections,sys,subprocess
from pathlib import Path
R=Path('/workspaces/repository/kprog/results');OUT=Path('/workspaces/kprog-raw/vfhist3')
def tsv(p):return list(csv.DictReader(p.open(),delimiter='\t'))
base=tsv(R/'verify-baseline-20261202/verdicts.tsv');bm={x['post']:x for x in base};groups=collections.defaultdict(list)
for line in (R/'verify-fix-20261202/g3-unbounded-min/requests-group.tsv').read_text().splitlines():groups[line.split('\t')[2]].append('scalar-stack-range-and-subtraction')
for x in tsv(R/'verify-fix-20261202/vfloop1/pointer-traces.tsv'):groups[x['post']].append('pointer-difference')
for line in (R/'verify-fix-20261202/vfmem/group2-before-89.tsv').read_text().splitlines():groups[line.split('\t')[0]].append('inner-map-shape')
for x in base:
 if any(t in x['error'] for t in ['infinite loop','jumps is too complex','invalid write to stack']):groups[x['post']].append('loop-jump-frame')
cohort=[dict(bm[p],groups=g,key=bm[p]['run']+'-'+p) for p,g in groups.items()]
index=tsv(Path('/workspaces/kprog-raw/coordinator/vindex.tsv'))
bykey=collections.defaultdict(list)
for x in index:bykey[x['request']].append(x)
census=tsv(R/'verify-census-x86/20261204T173059Z-refresh3/verdicts.tsv');cm={x['post']:x for x in census}
owners=collections.defaultdict(list)
for task,file in [('xframe','xframe37/programs.tsv'),('copyhelper','copyhelper/x86-requests.tsv'),('xpair','xpair3/requests.tsv')]:
 p=R/'verify-tasks'/file
 if file.endswith('programs.tsv'):ps=[x['post'] for x in tsv(p)]
 else:ps=[x.split('\t')[2] for x in p.read_text().splitlines()]
 for p in ps:owners[p].append(dict(line=task,evidence=str(p if False else R/'verify-tasks'/file)))
for x in cohort:
 obs=bykey[x['key']];acc=[o for o in obs if o['verdict']=='accepted'];valid=[o for o in obs if o['verdict'] in ['accepted','refused']];latest=max(valid,key=lambda o:o['time']) if valid else None
 x['census']=cm.get(x['post'],{});x['indexed_acceptances']=acc;x['latest_indexed']=latest;x['owners']=owners[x['post']]
 x['status']='retained-acceptance' if acc or x['census'].get('status')=='accepted' else ('owned' if x['owners'] else 'needs-refresh')
(OUT/'inventory.json').write_text(json.dumps(cohort,indent=2))
print('named',len(cohort),'groups',dict(collections.Counter(g for x in cohort for g in x['groups'])))
print('status',dict(collections.Counter(x['status'] for x in cohort)))
for x in cohort:
 if x['status']=='needs-refresh':print(x['app'],x['post'],x['entry'],'census',x['census'].get('status'),'latest',latest['task'] if (latest:=x['latest_indexed']) else '')
