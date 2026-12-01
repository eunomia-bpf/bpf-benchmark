"""Real-B check: a headlen guard whose threshold is a config word of unknown bits.

cil_from_host, cil_from_netdev and cil_to_netdev compare the headlen against
`__config_eth_header_length`, which B loads from the frozen read-only
.rodata.config map at a constant offset (the stock verifier then knows 14).
The generator cannot know the value, so the bound enters as threshold & 0xffff.
Regenerates the retained Cilium requests (check-logs.tar.gz, run 011952) with
the tree's generator and requires lowered >= 1 for the three entries and for
every entry the earlier suites already lowered; accepted entries without a
headlen guard stay at 0. No verifier run."""
import json,os,re,subprocess,tarfile,hashlib,glob
from pathlib import Path
ROOT=Path('/workspaces/repository');W=Path('/var/tmp/kprog-tmp/packet/cfgcheck');W.mkdir(parents=True,exist_ok=True)
with tarfile.open(ROOT/'kprog/results/x86-verify-20261201/check-logs.tar.gz') as t: t.extractall(W/'arch',filter='data')
stage={hashlib.sha256(p.read_bytes()).hexdigest():p for p in (ROOT/'vendor/build/native-bpf/x86/stage/cilium').glob('*.o')}
env=dict(os.environ,KPROG_KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-x86/vmlinux',BPFREJIT_NATIVE_LOADER_SO=str(ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'))
link=ROOT/'kprog/x86/native_lab/native_link/target/release/native-link'
want={'cil_from_host':1,'cil_from_netdev':1,'cil_to_netdev':1,'tail_ipv4_policy':1,'cil_host_policy':0,'tail_drop_notify':0}
got={}
for art in sorted(glob.glob(str(W/'arch/**/*_011952_*/**/generated/artifacts.json'),recursive=True)):
 a=json.load(open(art))
 s=a.get('symbol')
 if s not in want or s in got or a['native_sha256'] not in stage: continue
 out=W/('gen-'+s);subprocess.run(['rm','-rf',str(out)])
 r=subprocess.run(['python3',str(ROOT/'kprog/trusted_service.py'),'generate-post','1',str(stage[a['native_sha256']]),s,str(Path(art).parents[1]/'metadata.json'),str(out/'generated'),str(link),str(W/'cache')],env=env,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 assert r.returncode==0 and not json.loads(r.stdout.strip().splitlines()[-1])['error'],(s,r.stderr[-300:])
 err=[json.loads(l)['stderr'] for l in open(out/'generated/commands.jsonl') if json.loads(l)['command'][0].endswith('packet-bounds')][0]
 got[s]=int(re.search(r'packet length predicates lowered=(\d+)',err)[1])
assert set(got)==set(want),got
for s,v in want.items(): assert (got[s]>=1)==bool(v),(s,got[s])
print(json.dumps(got))
