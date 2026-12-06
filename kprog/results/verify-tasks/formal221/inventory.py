from pathlib import Path
import re,json,subprocess
repo=Path('/workspaces/repository');raw=Path('/workspaces/kprog-raw/formal221')
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True,stdin=subprocess.DEVNULL)
commits=[re.search(r'commit.sh: pushed ([0-9a-f]+)',(raw/(n+'-commit.log')).read_text()).group(1) for n in ['read','mask','action','prefix']]
base=(raw/'baseline.commit').read_text().strip();source=(raw/'make-check-source.commit').read_text().strip()
pattern=r'(?m)^\s*(?:private\s+)?theorem\s+([^\s(:]+)'
changed=sorted({p for c in commits for p in git('show','--format=','--name-only',c).splitlines() if p})
modules={}
for f in changed:
 old=re.findall(pattern,git('show',f'{base}:{f}'));new=re.findall(pattern,git('show',f'{source}:{f}'))
 modules[Path(f).name]={'before':old,'after':new,'existing_names_preserved':old==new}
prior=json.loads((repo/'kprog/results/verify-tasks/formal220/inventory.json').read_text())
after={}
for app in prior['after']:
 fs=git('ls-files',f'kprog/formal/KProgFormal/ClightRefinement/*{app}*.lean').splitlines()
 after[app]={'modules':len(fs),'theorems':sum(len(re.findall(pattern,git('show',f'{source}:{f}'))) for f in fs)}
num=[l.split('\t') for c in commits for l in git('show','--format=','--numstat',c).splitlines() if l]
inv={'baseline':base,'source_commit':source,'proof_commits':commits,'before':prior['after'],'after':after,'changed_module_theorems':modules,'existing_theorem_names_preserved':all(v['existing_names_preserved'] for v in modules.values()),'existing_theorem_count_in_changed_modules':sum(len(v['before']) for v in modules.values()),'added_proof_placeholders':sum(len(re.findall(r'\b(?:sorry|admit)\b',l[1:])) for c in commits for l in git('show','--format=',c).splitlines() if l.startswith('+') and not l.startswith('+++')),'production_lines_changed':0,'proof_lines_added':sum(int(l[0]) for l in num),'proof_lines_removed':sum(int(l[1]) for l in num),'scoped_O1_O2_O4_before':[4,1,1],'scoped_O1_O2_O4_after':[4,1,1],'method':'Recount tracked refinement modules and anchored theorem declarations at the check source commit; compare existing names per changed module with baseline. Scoped witness sources unchanged.'}
assert inv['existing_theorem_names_preserved'] and inv['added_proof_placeholders']==0
(raw/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
print(json.dumps({k:inv[k] for k in ['after','existing_theorem_names_preserved','existing_theorem_count_in_changed_modules','added_proof_placeholders','proof_lines_added','proof_lines_removed']}))
