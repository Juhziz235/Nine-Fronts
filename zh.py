from pathlib import Path
from collections import Counter, defaultdict
import os,struct,re,hashlib,sys
STEAM=Path(os.environ['NF_GAME'])
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(name):return str(name).lower().replace('/','\\')
class Big:
 def __init__(self,path):
    self.path=path
    with path.open('rb') as f:
        head=f.read(16)
        assert head[:4] in (b'BIG4',b'BIGF'),(path,head)
        cnt,off=struct.unpack('>II',head[8:])
        buf=f.read(off-16)
        self.files={}
        i=0
        for _ in range(cnt):
            start,size=struct.unpack_from('>II',buf,i)
            end=buf.index(b'\0',i+8)
            name=buf[i+8:end].decode('latin1')
            self.files[norm(name)]=(name,start,size)
            i=end+1
 def read(self,name):
    _,start,size=self.files[norm(name)]
    with self.path.open('rb') as f:
        f.seek(start)
        return f.read(size)
def bigwrite(path,items):
 entries=[]
 for name,b in items.items():
    n=name.replace('/','\\').encode('ascii')+b'\0'
    entries.append((n,b))
 off=16+sum(len(n)+8 for n,b in entries)+8
 total=off+sum(len(b) for n,b in entries)
 with path.open('wb') as f:
    f.write(b'BIGF'+struct.pack('<I',total)+struct.pack('>II',len(entries),off))
    for n,b in entries:
        f.write(struct.pack('>II',off,len(b))+n)
        off+=len(b)
    f.write(b'L219\0\0\0\0')
    for n,b in entries:f.write(b)
class Game:
 def __init__(self,root):
    self.root=root;self.d={};self.inputs={}
    # No loose files, workshop folders, third-party archives or user profile overrides.
    paths=[root/n for n in ('PatchData.big','PatchINI.big','PatchWindow.big','PatchZH.big','INIZH.big','MapsZH.big','WindowZH.big')]
    paths.append(root/'ZH_Generals/maps.big')
    for p in paths:
        if not p.is_file():continue
        a=Big(p)
        for key in a.files:self.d.setdefault(key,a)
    for p in sorted(root.glob('*ZH.big')):
        if not re.fullmatch(r'(?i)(?:Chinese|TChinese|ChineseTraditional|TraditionalChinese|English|French|German2?|Korean[a]?|Italian|Spanish|Polish|Brazilian|Portuguese|BrazilianPortuguese|PortugueseBrazil|Brazil|PTBR)ZH\.big',p.name):continue
        a=Big(p)
        for key in a.files:
            if re.fullmatch(r'data\\[^\\]+\\generals\.csf',key):
                self.d[key]=a
 def read(self,name):
    key=norm(name)
    x=self.d[key]
    data=x.read(key)
    if key not in self.inputs:
        self.inputs[key]=[x.path.relative_to(self.root).as_posix(),sha(data)]
    return data
 def ini(self,name):
    return self.read('data/ini/'+name+'.ini').decode('latin1')
 def find(self,pattern):
    return sorted(k for k in self.d if re.search(pattern,k,re.I))
def block(text,typ,name):
    return re.search(r'(?ims)^'+typ+r'[ \t]+'+re.escape(name)+r'(?=[ \t;\r\n]|$).*?^End\b[^\n]*',text)[0]
