#!/usr/bin/env python3
"""Factor retained cross-ISA aggregate ratios; never infer equal work or causality."""
from pathlib import Path
from io import StringIO
from fractions import Fraction
import collections,csv,hashlib,subprocess
OUT=Path(__file__).resolve().parent
REF='b8efddcb5629752e36f0af4c5b02746e4afb205a'
PATH='kprog/results/arm64-perf-analysis-20261130/program-counters.tsv'
data=subprocess.check_output(['git','show',REF+':'+PATH],stdin=subprocess.DEVNULL)
sums=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(StringIO(data.decode()),delimiter='\t'):
    if r['included']!='1':continue
    arch,app=r['source'].split('-',1); key=(app,arch,r['phase'])
    sums[key][0]+=int(r['run_time_ns']);sums[key][1]+=int(r['run_cnt']);sums[key][2]+=1
notes={
 'OTel':'ARM native aggregate is lower; ARM eBPF baseline is also much lower; near-parity speedups are not evidence ARM is absolutely slower',
 'BCC':'ARM native aggregate is lower, but its eBPF baseline has a larger relative advantage; within-ARM sys_exit regression remains separately localized',
 'Cilium':'ARM native aggregate is higher by a larger factor than its eBPF baseline; caller durations can include tail descendants; actual code/mix equivalence absent',
 'Tetragon':'ARM speedup ratio exceeds x86; repeated-probe groups and different dispatch mixes prevent an equal-work ISA conclusion',
 'Tracee':'ARM native aggregate is higher while baseline gap is smaller; prior shape partition localizes counters, not cause; exact x86 raw input mismatch remains',
 'Katran':'ARM native aggregate is higher while ARM eBPF baseline is lower; selected P has no exclusive loop; installed-path cause unresolved',
}
rows=[]
for app in ('OTel','BCC','Cilium','Tetragon','Tracee','Katran'):
    means={}; row=dict(app=app,counter_commit=REF,counter_ledger_sha256=hashlib.sha256(data).hexdigest())
    for arch in ('arm64','x86'):
        for phase,label in (('baseline','ebpf'),('post_rejit','native')):
            ns,calls,instances=sums[(app,arch,phase)];means[(arch,label)]=Fraction(ns,calls)
            row.update({arch+'_'+label+'_time_ns':ns,arch+'_'+label+'_calls':calls,arch+'_'+label+'_included_instances':instances,arch+'_'+label+'_ns':round(float(means[(arch,label)]),9)})
    base=means[('arm64','ebpf')]/means[('x86','ebpf')]
    native=means[('arm64','native')]/means[('x86','native')]
    arm=means[('arm64','ebpf')]/means[('arm64','native')];x86=means[('x86','ebpf')]/means[('x86','native')]
    relative=arm/x86
    row.update(arm64_speedup=round(float(arm),9),x86_speedup=round(float(x86),9),ebpf_ARM_over_x86=round(float(base),9),native_ARM_over_x86=round(float(native),9),relative_speedup_ARM_over_x86=round(float(relative),9),ebpf_ARM_delta_pct=round(float((base-1)*100),6),native_ARM_delta_pct=round(float((native-1)*100),6),interpretation=notes[app],scope='retained phase-weighted aggregates only; distinct hosts, inputs, attachments, call mixes and tail chains are not normalized; no causal ISA/compiler or future-fix attribution')
    rows.append(row)
with (OUT/'app-cross-isa-factors.tsv').open('w') as f:
    w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
for r in rows:print(r['app'],'baseline ARM/x86',r['ebpf_ARM_over_x86'],'native ARM/x86',r['native_ARM_over_x86'],'relative speedup',r['relative_speedup_ARM_over_x86'])
