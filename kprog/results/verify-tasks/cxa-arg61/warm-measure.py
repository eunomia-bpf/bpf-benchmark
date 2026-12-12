"""Measure the ARM64 full-register recipe change from its retained allocation input."""
import hashlib,json,re,subprocess,sys,time
from pathlib import Path
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-arg57');raw=Path('/workspaces/kprog-raw/cxa-arg57');scratch=Path('/var/tmp/kprog-tmp/cxa-arg57/mir')
sys.path[:0]=[str(work/'kprog'),str(work/'kprog/arm64/micro-prog')]
import verifier_shaping as s
from frame_webs import pack_frame_webs
from arm64_frame_layout import frame_measurement_mir,redirect_zext32_compare
pin=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
source=scratch/'webs-input.mir';document=source.read_text();input_hash=hashlib.sha256(document.encode()).hexdigest();started=time.monotonic()
document,webs=pack_frame_webs(document,preserve_access_widths=True,live_byte_ranges=True,separate_discriminator_slots=True)
document,byte_lifetimes=s.narrow_byte_frame_lifetimes(document,full_width=True,preserve_discriminators=True)
document,_=s.pack_byte_frame_storage(document)
document,byte_storage=s.reuse_frame_storage(document,full_width_bytes=True)
document,comparisons=redirect_zext32_compare(document)
prefix=(scratch/'argument.bpf.ordered.mir').read_text().split('\n---\n',1)[0]
measurement=scratch/'word-aliases.measurement.mir';measurement.write_text(frame_measurement_mir(prefix+'\n---\n'+document))
frame=scratch/'word-aliases.frame.mir'
command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(measurement),'-o',str(frame)]
with(raw/'word-aliases-frame-command.log').open('w')as out:subprocess.run(command,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,check=True)
sizes=list(map(int,re.findall(r'^  stackSize: +(\d+)$',frame.read_text(),re.M)))
report=dict(sizes=sizes,rounded=[((n+31)//32)*32 for n in sizes],source_before_commit='7cb1afa687',measured_source_commit=pin,input_sha256=input_hash,seconds=time.monotonic()-started,changes=[dict(frame_value_webs=webs),dict(arm64_byte_frame_lifetimes=byte_lifetimes),dict(arm64_byte_storage=byte_storage),dict(redirect_zext32_compare=comparisons)])
(raw/'mir-trial-word-aliases.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(frames=sizes,rounded=report['rounded'],rematerialized=webs.get('rematerialized'),extent=webs.get('extent'),seconds=report['seconds'])),flush=True)
