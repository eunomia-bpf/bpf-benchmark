from pathlib import Path
import re,json,subprocess
repo=Path('/workspaces/repository'); raw=Path('/workspaces/kprog-raw/formal217')
base=(raw/'baseline.commit').read_text().strip(); source=(raw/'make-check-source.commit').read_text().strip()
commits=['87703010b008958702a96c819aec73d07a8ffc9f','792bc9e90777998e76692d36b1c8402ba9540619','ca86fd31d365083b38078a0ee5d558fcbc66a719']
def git(*args): return subprocess.check_output(['git',*args],cwd=repo,text=True)
changed=git('diff','--name-only',base,source,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
pattern=r'(?m)^\s*(?:private\s+)?theorem\s+([^\s(:]+)'
mods={}
for f in changed:
 old=re.findall(pattern,git('show',f'{base}:{f}')); new=re.findall(pattern,(repo/f).read_text())
 mods[Path(f).name]={'before':old,'after':new,'all_existing_names_preserved':old==new}
prior=json.loads((repo/'kprog/results/verify-tasks/formal216/inventory.json').read_text())
after={}
for app in prior['after']:
 fs=git('ls-files',f'kprog/formal/KProgFormal/ClightRefinement/*{app}*.lean').splitlines()
 after[app]={'modules':len(fs),'theorems':sum(len(re.findall(pattern,(repo/f).read_text())) for f in fs)}
lines=[l.split('\t') for c in commits for l in git('show','--format=','--numstat',c).splitlines() if l]
inv={'baseline':base,'source_commit':source,'before':prior['after'],'after':after,'changed_module_theorems':mods,'existing_theorem_names_preserved':all(m['all_existing_names_preserved'] for m in mods.values()),'existing_theorem_count_in_changed_modules':sum(len(m['before']) for m in mods.values()),'added_proof_placeholders':sum(len(re.findall(r'\b(?:sorry|admit)\b',l[1:])) for c in commits for l in git('show','--format=',c).splitlines() if l.startswith('+') and not l.startswith('+++')),'production_lines_changed':0,'proof_commits':commits,'proof_lines_added':sum(int(l[0]) for l in lines),'proof_lines_removed':sum(int(l[1]) for l in lines),'scoped_O1_O2_O4_before':[4,1,1],'scoped_O1_O2_O4_after':[4,1,1],'method':'Recount tracked refinement modules and anchored theorem declarations; compare every changed module with baseline. Scoped witness sources unchanged.'}
(raw/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n'); print('inventory:',json.dumps({k:inv[k] for k in ['after','existing_theorem_names_preserved','existing_theorem_count_in_changed_modules','added_proof_placeholders','proof_lines_added','proof_lines_removed']}))
