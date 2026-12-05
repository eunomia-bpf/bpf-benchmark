"""Recover the retained function graph without changing compiler source."""
import argparse,gzip,hashlib,json,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
with gzip.open(a.source,'rt') as stream:text=stream.read().split('\n---\n')[0]
start=re.search(r'^  define .*?@trusted_x86_x86_sim_xdp\(',text,re.M).start();end=start+re.search(r'^  }$',text[start:],re.M).end();function=text[start:end]
definitions={};blocks={};block=None
for line in function.splitlines():
 line=line.strip();m=re.match(r'(\d+):',line)
 if m:block=int(m[1])
 blocks.setdefault(block,[]).append(line);m=re.match(r'(%[\w.]+) = (.*)',line)
 if m:definitions[m[1]]=dict(block=block,operation=m[2])
a.output.write_text(json.dumps(dict(defs=definitions,blocks=blocks)))
print(json.dumps(dict(definitions=len(definitions),blocks=len(blocks),archive_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),graph_sha256=hashlib.sha256(a.output.read_bytes()).hexdigest())))
