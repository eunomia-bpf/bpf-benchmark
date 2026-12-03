from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy14')
R=Path('/workspaces/kprog-raw/atetcopy/continuation14')
base='e578d1ec88a1d29ffc04320c0d70ad09220b4ab8'
paths=['kprog/arm64/arm64_sim_local_bpf.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py','kprog/arm64/trusted_specializer.py']
for name in paths:
 (W/name).write_bytes(subprocess.check_output(['git','show','0a27d3ffa0:'+name],cwd=W))
p=subprocess.run(['git','apply','--check','/workspaces/kprog-raw/atetcopy/atetcopy4/candidate12.patch'],cwd=W,capture_output=True,text=True)
print(p.stdout,p.stderr)
if p.returncode:raise SystemExit(p.returncode)
subprocess.run(['git','apply','/workspaces/kprog-raw/atetcopy/atetcopy4/candidate12.patch'],cwd=W,check=True)
# Compose e578d1ec88 with candidate12 at their overlapping branch cases.
p=W/'kprog/arm64/arm64_sim_local_bpf.h';s=p.read_text()
for typ in ('__u32','__u64'):
 old=f'if (({typ})__a64_cmp_lhs > ({typ})__a64_cmp_rhs) {{ EFFECT; goto LABEL; }}'
 new=old+' '+chr(92)+'\n'+ '            } else if ((COND) == ARM64_COND_CS) { '+chr(92)+'\n'+f'                if (({typ})__a64_cmp_lhs >= ({typ})__a64_cmp_rhs) {{ EFFECT; goto LABEL; }}'
 assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s)
p=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py';s=p.read_text()
old="                if branch.mnemonic in {'b.gt', 'b.lt', 'b.hi', 'b.ls'} and branch.addr not in incoming:"
new="""                # Power-of-two CS bounds retain the existing flag lowering:
                # LLVM can turn a direct comparison into a masked temporary.
                cs_limit = (parse_imm(insn.operands[1])
                            if branch.mnemonic in {'b.hs', 'b.cs'} and
                            insn.operands[1].startswith('#') else 0)
                if (branch.mnemonic in {'b.gt', 'b.lt', 'b.hi', 'b.ls'} or
                        cs_limit > 0 and cs_limit & (cs_limit - 1)) and branch.addr not in incoming:"""
assert s.count(old)==1;s=s.replace(old,new);p.write_text(s)
(R/'candidate-relative-e578.patch').write_bytes(subprocess.check_output(['git','diff',base,'--',*paths],cwd=W))
(R/'diagnostic-generator-base.txt').write_text(base+'\n')
(R/'worktree.patch').write_bytes(subprocess.check_output(['git','diff','HEAD'],cwd=W))
(R/'requests.tsv').write_bytes(Path('/workspaces/kprog-raw/atetcopy/continuation13/requests.tsv').read_bytes())
s=Path('/workspaces/kprog-raw/atetcopy/continuation13/generate.sh').read_text().replace('atetcopy13','atetcopy14').replace('continuation13','continuation14')
(R/'generate.sh').write_text(s)
s=Path('/workspaces/kprog-raw/atetcopy/continuation13/package.py').read_text().replace('atetcopy13','atetcopy14').replace('continuation13','continuation14')
(R/'package.py').write_text(s)
