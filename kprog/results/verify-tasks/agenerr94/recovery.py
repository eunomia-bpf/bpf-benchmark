from pathlib import Path
import subprocess,urllib.request
D=Path('/home/yunwei37/kprog-verify/agenerr92')
base='http://10.42.1.21:44983/'
a=D/'agenerr92-000-result.tar.gz'
if a.exists():
    r=urllib.request.urlopen(urllib.request.Request(base+a.name,data=a.read_bytes(),method='POST'),timeout=120)
    print('existing archive uploaded',r.status)
else:
    verdicts=list((D/'ws/kprog-raw/agenerr92/agenerr92-000-verdicts').glob('*.json'))
    assert not verdicts, 'existing verdict files require collection'
    old=(D/'worker.log').read_text()
    assert "can't open file" in old and 'load.py' in old, 'inspect prior worker outcome'
    assert not (D/'agenerr92-000-guest.log').exists(), 'existing guest log requires inspection'
    assert not (D/'worker94.pid').exists(), 'continuation already launched'
    p=D/'load.py';p.write_bytes(urllib.request.urlopen(base+'load.py',timeout=30).read())
    s=p.read_text();assert "'-m','4G'" in s
    p.write_text(s.replace("'-m','4G'", "'-m','16G'"))
    with (D/'worker94.log').open('xb') as log:
        worker=subprocess.Popen(['nohup','python3',str(p),'1'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    (D/'worker94.pid').write_text(str(worker.pid)+'\n')
    print('first guest worker started',worker.pid,'memory=16G; existing agenerr92 reservation retained')
