from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy16');R=Path('/workspaces/kprog-raw/atetcopy/continuation16');M=Path('/workspaces/repository')
base='7781c68d5869b526b48467520eb0ab2d18a4bc53'
paths=['kprog/arm64/arm64_sim_local_bpf.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py','kprog/arm64/trusted_specializer.py']
for n in paths:(W/n).write_bytes(subprocess.check_output(['git','show',base+':'+n],cwd=W))
subprocess.run(['git','apply',str(M/'kprog/results/verify-tasks/atetcopy/continuation15-candidate-relative-7781.patch')],cwd=W,check=True)
p=W/paths[0];s=p.read_text();old='__attribute__((noinline)) __u64 arm64_sim_bpf_copy_scalar8(';assert s.count(old)==1;p.write_text(s.replace(old,'static '+old))
(R/'diagnostic-generator-base.txt').write_text(base+'\n')
(R/'candidate-relative-7781.patch').write_bytes(subprocess.check_output(['git','diff',base,'--',*paths],cwd=W))
(R/'worktree.patch').write_bytes(subprocess.check_output(['git','diff','HEAD'],cwd=W))
(R/'requests.tsv').write_bytes(Path('/workspaces/kprog-raw/atetcopy/continuation15/requests.tsv').read_bytes())
for name in ('generate.sh','package.py','spark-load.py','spark-unpack.py'):
 s=Path('/workspaces/kprog-raw/atetcopy/continuation15',name).read_text().replace('atetcopy15','atetcopy16').replace('continuation15','continuation16');(R/name).write_text(s)
