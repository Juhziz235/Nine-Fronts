from zh import *
class Csf:
 def __init__(self,b):
    self.raw=b;self.labels={};self.items={};self.edits={}
    assert b[:4]==b' FSC'
    n,m=struct.unpack_from('<II',b,8)
    p=24;total=0
    for _ in range(n):
        l=p;assert b[p:p+4]==b' LBL'
        count,size=struct.unpack_from('<II',b,p+4);p+=12
        name=b[p:p+size].decode('latin1');p+=size
        vals=[]
        for _ in range(count):
            tag=b[p:p+4];assert tag in (b' RTS',b'WRTS')
            s=2*struct.unpack_from('<I',b,p+4)[0];p+=8
            vals.append(bytes(x^255 for x in b[p:p+s]).decode('utf-16le','surrogatepass'));p+=s
            if tag==b'WRTS':p+=4+struct.unpack_from('<I',b,p)[0]
        self.labels[name.lower()]=vals[0] if vals else ''
        self.items[name]=(l,p,count)
        total+=count
    assert p==len(b) and m==total and n==len(self.items),(p,len(b),m,total,n,len(self.items))
 def set(self,name,val):
    self.edits[name.lower()]=(name,val)
 def dump(self):
    n=m=0;out=bytearray(self.raw[:24])
    for key,(i,j,count) in self.items.items():
        if key.lower() in self.edits:continue
        out+=self.raw[i:j];n+=1;m+=count
    for key,v in self.edits.values():
        k=key.encode('latin1');s=v.encode('utf-16le')
        out+=b' LBL'+struct.pack('<II',1,len(k))+k+b' RTS'+struct.pack('<I',len(s)//2)+bytes(x^255 for x in s)
        n+=1;m+=1
    struct.pack_into('<II',out,8,n,m)
    return bytes(out)
