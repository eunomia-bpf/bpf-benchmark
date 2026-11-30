"""Compress completed, owned comparison evidence, retaining every original byte."""
from datetime import datetime, timezone
from pathlib import Path
import gzip, hashlib, json, os, sys
RAW=Path('/workspaces/kprog-raw/perf/post-verdict-20261130/generation-comparison-20261130')
assert not Path('/proc/171764').exists(), 'Original comparison writer is still alive'
rows=[]
for name in sys.argv[1:]:
 assert name in ['historical-otel.json','historical-bcc.json','historical-cilium.json','historical-tetragon.json','historical-tracee.json','post-verdicts.json','comparison.json']
 source=RAW/name;target=RAW/(name+'.gz');temporary=RAW/(name+'.gz.tmp')
 assert source.is_file() and not target.exists() and not temporary.exists()
 before=source.stat();digest=hashlib.sha256()
 with source.open('rb') as src,temporary.open('xb') as dst:
  with gzip.GzipFile(fileobj=dst,mode='wb',compresslevel=1,mtime=0) as z:
   for block in iter(lambda:src.read(1024*1024),b''):digest.update(block);z.write(block)
  dst.flush();os.fsync(dst.fileno())
 restored=hashlib.sha256();length=0
 with gzip.open(temporary,'rb') as z:
  for block in iter(lambda:z.read(1024*1024),b''):restored.update(block);length+=len(block)
 assert length==before.st_size and restored.digest()==digest.digest()
 assert (source.stat().st_size,source.stat().st_mtime_ns)==(before.st_size,before.st_mtime_ns)
 temporary.rename(target)
 fd=os.open(RAW,os.O_RDONLY);os.fsync(fd);os.close(fd)
 source.unlink()
 row=dict(source=str(source),compressed=str(target),original_bytes=length,original_sha256=digest.hexdigest(),compressed_bytes=target.stat().st_size,restored_bytes_equal=True)
 rows.append(row)
 with (RAW/'compression-receipts.jsonl').open('a') as f:f.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),**row))+'\n');f.flush();os.fsync(f.fileno())
 print(json.dumps(row),flush=True)
