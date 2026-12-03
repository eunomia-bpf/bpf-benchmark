from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy15')
R=Path('/workspaces/kprog-raw/atetcopy/continuation15')
base='7781c68d5869b526b48467520eb0ab2d18a4bc53'
paths=['kprog/arm64/arm64_sim_local_bpf.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py','kprog/arm64/trusted_specializer.py']
for name in paths:
 (W/name).write_bytes(subprocess.check_output(['git','show',base+':'+name],cwd=W))
patch='/workspaces/repository/kprog/results/verify-tasks/atetcopy/continuation14-candidate-relative-e578.patch'
p=subprocess.run(['git','apply','--reject',patch],cwd=W,capture_output=True,text=True)
print(p.stdout,p.stderr)
reject=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py.rej'
assert p.returncode == 1 and reject.exists()
text=reject.read_text()
assert text.count('@@') == 2 and 'CMP across a flag-preserving MOV' in text
insertion=''.join(line[1:]+chr(10) for line in text.splitlines() if line.startswith('+') and not line.startswith('+++'))
generator=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py'
g=generator.read_text();anchor="            if insn.mnemonic == 'cmp' and index + 1 < len(insns):"
assert g.count(anchor)==1
generator.write_text(g.replace(anchor,insertion+anchor));reject.unlink()
(R/'candidate-relative-7781.patch').write_bytes(subprocess.check_output(['git','diff',base,'--',*paths],cwd=W))
(R/'diagnostic-generator-base.txt').write_text(base+chr(10))
(R/'worktree.patch').write_bytes(subprocess.check_output(['git','diff','HEAD'],cwd=W))
(R/'requests.tsv').write_bytes(Path('/workspaces/kprog-raw/atetcopy/continuation14/requests.tsv').read_bytes())
for name in ('generate.sh','package.py'):
 s=Path('/workspaces/kprog-raw/atetcopy/continuation14',name).read_text().replace('atetcopy14','atetcopy15').replace('continuation14','continuation15')
 (R/name).write_text(s)
