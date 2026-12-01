#!/usr/bin/env python3
"""Record committed readiness/snapshot semantics; no snapshot, workload or shim execution."""
from pathlib import Path
import csv,hashlib,subprocess
OUT=Path(__file__).resolve().parent
REF='d1a6a435471d4e4a1b97e9ef5fb8b6a914899734'
OLDER='efda1c107'
SERVICE='5e6c72a5226058ead926c52ed95a71520527641e'
def get(ref,path):return subprocess.check_output(['git','show',ref+':'+path],stdin=subprocess.DEVNULL)
def sha(b):return hashlib.sha256(b).hexdigest()
blocks=[
 ('application threshold','runner/libs/app_runners/tetragon.py',35,42,'min_programs100 and stable_seconds_override0; not full policy manifest completion'),
 ('readiness ID population','runner/libs/rejit.py',314,328,'positive unique IDs returned by list_progs, without a live info query here'),
 ('readiness return','runner/libs/rejit.py',365,388,'threshold with zero stable duration permits return before the loader has finished the application'),
 ('registry enumeration','bpfopt/shim/libbpfrejit_shim.c',1175,1212,'list_progs enumerates registry entries; no per-entry query_prog_info success filter'),
 ('load scope lock','bpfopt/shim/libbpfrejit_shim.c',477,482,'native BPF_PROG_LOAD holds read lock for this syscall scope'),
 ('last completion and quiet heuristic','bpfopt/shim/shim_native_loader.h',4,32,'scope exit stamps last end then unlocks; quiet helper tests last end age2s or loop cap180s, not application completion'),
 ('live snapshot query','bpfopt/shim/shim_measure.h',6,27,'snapshot obtains fd by kernel ID and queries live program info; failed query not emitted'),
 ('start snapshot lifetime','bpfopt/shim/shim_measure.h',48,80,'wait quiet then acquire write lock, snapshot and release before returning; lock not held for workload'),
 ('finish population and late arrivals','bpfopt/shim/shim_measure.h',95,145,'iterate current registry; query live info; late arrivals included from zero initial counters; no fixed-cohort intersection'),
 ('discovery entry points','bpfopt/shim/shim_state.h',984,1057,'discovery can add fd/kernel-discovered entries; registry count is not a manifest attachment count'),
 ('command log placement','bpfopt/shim/libbpfrejit_shim.c',1445,1455,'command log occurs before snapshot handler and its wait/lock; timestamp is request receipt'),
]
rows=[]
for role,path,lo,hi,meaning in blocks:
    data=get(REF,path); old=get(OLDER,path); later=get(SERVICE,path)
    if data!=old or data!=later:raise ValueError('source versions differ; do not apply one snapshot interpretation to both cuts: '+path)
    block=b''.join(data.splitlines(keepends=True)[lo-1:hi])
    rows.append(dict(role=role,revision=REF,path=path,source_sha256=sha(data),same_as_run11_source=OLDER,same_as_service_source=SERVICE,first_line=lo,last_line=hi,block_sha256=sha(block),interpretation=meaning,scope='source-only; identical source cuts do not identify runtime socket responses, live registry membership, lock schedule or attachment completion'))
with (OUT/'phase-snapshot-sources.tsv').open('w') as f:
    w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
print('SOURCE BLOCKS',len(rows),'same as efda and5e6c72; no runtime snapshot or shim invoked')
