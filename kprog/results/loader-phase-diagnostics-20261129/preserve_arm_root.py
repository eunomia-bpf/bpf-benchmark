"""Preserve experiment records before replacing the canonical ARM runtime root."""
from pathlib import Path
import datetime
import filecmp
import fcntl
import json
import os
import resource
import subprocess
import sys
import tarfile

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'.cache/qemu-arm64-root'
if len(sys.argv) != 2:
    raise SystemExit('usage: preserve_arm_root.py OUTPUT_LABEL')
OUT=Path(__file__).resolve().parent/sys.argv[1]
LOCATIONS=['root','home','tmp','var/tmp','var/log','run','mnt','media','srv','opt','workspaces','perf-observe']


def main():
    os.sched_setaffinity(0,{16,18})
    resource.setrlimit(resource.RLIMIT_AS,(48*1024**3,48*1024**3))
    OUT.mkdir(exist_ok=False)
    with open('/workspaces/.agent-state/kprog-lanes/locks/image','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_SH)
        guests=[]
        for p in Path('/proc').iterdir():
            if not p.name.isdigit():
                continue
            try:
                exe=(p/'exe').readlink()
            except (FileNotFoundError,ProcessLookupError,PermissionError):
                continue
            if 'qemu-system-aarch64' in exe.name:
                guests.append(int(p.name))
        assert not guests,guests
        assert BASE.is_dir() and not BASE.is_symlink()
        keep={};host={};links={}
        for location in LOCATIONS:
            for directory,dirs,files in os.walk(BASE/location,followlinks=False):
                for name in dirs+files:
                    p=Path(directory)/name
                    if p.is_symlink():
                        links[str(p.relative_to(BASE))]=os.readlink(p)
                for name in files:
                    p=Path(directory)/name
                    if p.is_symlink() or not p.is_file():
                        continue
                    key=str(p.relative_to(BASE));row=dict(bytes=p.stat().st_size)
                    hp=Path('/'+key)
                    if location=='workspaces' and hp.is_file() and filecmp.cmp(p,hp,shallow=False):
                        host[key]=row
                    else:
                        keep[key]=row
        for p in BASE.iterdir():
            if p.is_file() and not p.is_symlink() and p.name!='.dockerenv':
                keep[p.name]=dict(bytes=p.stat().st_size)
        archive=OUT/'root-records.tar.gz'
        with tarfile.open(archive,'w:gz') as tar:
            for key in sorted(keep):
                tar.add(BASE/key,arcname=key,recursive=False)
            for key in sorted(links):
                tar.add(BASE/key,arcname=key,recursive=False)
        seen=set();seen_links=set()
        with tarfile.open(archive,'r:gz') as tar:
            for member in tar:
                if member.issym():
                    assert member.linkname==links[member.name]
                    seen_links.add(member.name)
                else:
                    assert member.isfile() and member.size==keep[member.name]['bytes']
                    with tar.extractfile(member) as packed,(BASE/member.name).open('rb') as original:
                        while chunk:=packed.read(1024*1024):
                            assert original.read(len(chunk))==chunk,member.name
                        assert original.read(1)==b''
                    seen.add(member.name)
        assert seen==set(keep) and seen_links==set(links)
        record=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),canonical_root=str(BASE),locations=LOCATIONS,archived_files=keep,host_matching_files=host,symlinks=links,archive=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size),all_archive_members_byte_equal=True,active_arm_guests=guests,scope='Read-only preservation before canonical ARM root refresh. Listed user/runtime locations and root controls retained; byte-equal workspace files remain at their host paths. OS/tools/kernel/modules/app build payloads remain rebuildable. No root replacement or product change.')
        (OUT/'preservation.json').write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps(dict(archived_files=len(keep),host_matching_files=len(host),symlinks=len(links),archive=record['archive'],all_archive_members_byte_equal=True)))


if __name__=='__main__':
    main()
