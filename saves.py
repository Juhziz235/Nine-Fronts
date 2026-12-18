"""Make a *new* checkpoint only for old stage-to-map combinations that no longer line up."""
from pathlib import Path
import re,struct,hashlib
from campaign import tags

def checkpoint(raw,routes):
    if not raw.startswith(b'\x0fCHUNK_GameState') or raw[20:25]!=b'\x02\x01\0\0\0':return
    end=20+int.from_bytes(raw[16:20],'little')
    if not raw.startswith(b'\x0eCHUNK_Campaign',end):return
    campaign=raw[end+20:end+75].lower()
    match=re.match(rb'\x0bchallenge_([0-9])\x09mission0([789])',campaign)
    if not match:return
    p,n=map(int,match.groups())
    start=26+raw[25]
    old=raw[26:start].lower().replace(b'/',b'\\')
    if not re.fullmatch(rb'maps\\gc_\w+\\gc_\w+\.map',old):return
    idx=routes[str(p)][n-1]
    name=tags[idx] if idx!=9 else 'GC_NFLeang'
    new=f'Maps\\{name}\\{name}.map'.encode()
    if old==new.lower():return
    # The original stage-seven checkpoint is playable directly via the ChinaBoss alias.
    if old==b'maps\\gc_chinaboss\\gc_chinaboss.map' and idx==7:return
    title=start+16
    if title>=end:return
    finish=title+1+2*raw[title]
    if finish>end or raw[title]>245:return
    text=raw[title+1:finish].decode('utf-16le',errors='replace')
    if text.startswith('[NF] '):return
    label=('[NF] '+text).encode('utf-16le')
    fields=raw[20:25]+bytes([len(new)])+new+raw[start:title]+bytes([len(label)//2])+label+raw[finish:end]
    return raw[:16]+struct.pack('<I',len(fields))+fields+raw[end:]

def import_checkpoints(folder,routes):
    created=[]
    for path in sorted(Path(folder).glob('*.sav')):
        if path.stat().st_size>65536:continue
        raw=path.read_bytes()
        converted=checkpoint(raw,routes)
        if not converted:continue
        filename='NF_'+hashlib.sha256(converted).hexdigest()[:14]+'.sav'
        dest=path.with_name(filename)
        if dest.exists():continue
        with dest.open('xb') as f:f.write(converted)
        created.append(dest.name)
    return created

