# host: spark1
set -eu
uname -m
uname -r
python3 - <<'KERNEL_RELEASE'
from pathlib import Path
image=Path('/home/yunwei37/kprog-arm64/Image')
data=image.read_bytes()
prefix=b'Linux version '
start=data.find(prefix)
if start<0:raise RuntimeError('Kernel Image release string is absent')
print(data[start:data.find(b'\0',start)].decode(errors='replace')[:320])
KERNEL_RELEASE
