"""Compare retained earlier tracepoint cache code with the fresh diagnostic capture."""
from pathlib import Path
import datetime
import difflib
import json
import os
import re
import subprocess

HERE=Path(__file__).resolve().parent
LIVE=HERE/'live-tracepoint-518'


def instructions(path,stem):
    command=['objdump','-D','--no-show-raw-insn','-b','binary','-m','i386:x86-64',str(path)]
    result=subprocess.run(command,text=True,capture_output=True)
    (HERE/(stem+'.dis')).write_text(result.stdout)
    (HERE/(stem+'.stderr')).write_text(result.stderr)
    result.check_returncode()
    lines=[line.split('\t',1)[-1] for line in result.stdout.splitlines() if re.match(r'^\s*[0-9a-f]+:\t',line)]
    lines=[re.sub(r'0xffffffff[0-9a-f]{8}','<kernel>',line) for line in lines]
    lines=[re.sub(r'^(j\w+|call)\s+0x[0-9a-f]+',r'\1 <target>',line) for line in lines]
    return dict(command=command,returncode=result.returncode,lines=lines)


def main():
    os.sched_setaffinity(0,{16,18})
    captured=json.loads((HERE/'captured-code-v3.json').read_text())
    old=next(row for capture in captured['captures'] for row in capture['selected'] if row['entry']=='generic_tracepoint_event')
    earlier=HERE/(old['output']+'.blob.bin')
    before=instructions(earlier,'live-compare-earlier-tracepoint')
    guest=json.loads((LIVE/'guest.json').read_text())
    rows=[]
    for entry in guest['cache']:
        folder=LIVE/'cache'/entry['container']/entry['key']
        blob=folder/(entry['key']+'.blob.bin')
        stem='live-compare-'+entry['key']
        after=instructions(blob,stem)
        plans=[json.loads(p.read_text()) for p in sorted(folder.glob('*link-plan.json'))]
        diff='\n'.join(difflib.unified_diff(before['lines'],after['lines'],fromfile=old['output'],tofile=str(blob.relative_to(HERE))))+'\n'
        (HERE/(stem+'.diff')).write_text(diff)
        rows.append(dict(container=entry['container'],key=entry['key'],blob=str(blob.relative_to(HERE)),bytes=blob.stat().st_size,earlier_bytes=earlier.stat().st_size,decoded_lines=[len(before['lines']),len(after['lines'])],normalized_instruction_text_equal=before['lines']==after['lines'],constants_equal=[old['plan']['const_values']==plan['const_values'] for plan in plans],plans=plans,command=after['command'],diff=stem+'.diff'))
    result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),earlier=old['output'],earlier_plan=old['plan'],guest=guest,comparisons=rows,installed_dump=(LIVE/'dump.log').read_text(),scope=['Earlier retained code is image6b88; fresh diagnostic code is image518, a separate execution from rotate image4ac.','Raw cache blobs precede map patching; installed JIT dumps, plans, constants and relocations are retained separately.','Address-normalized instruction text masks branch/call destinations and kernel literals; it supplies operation-shape evidence, with byte/control-flow/binding equivalence and timing causality separate.'])
    (HERE/'live-tracepoint-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([{k:row[k] for k in ['key','bytes','earlier_bytes','decoded_lines','constants_equal']} for row in rows],indent=2))


if __name__=='__main__':
    main()
