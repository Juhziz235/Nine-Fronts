from zh import *
def unpack(b):
 if b[:4]==b'CkMp':return b
 assert b[:4]==b'EAR\0' and b[8:10]==b'\x10\xfb',b[:16]
 n=int.from_bytes(b[4:8],'little')
 i=13
 out=bytearray()
 while i<len(b):
    a=b[i];i+=1
    if a<128:
        u=a&3;count=3+((a>>2)&7);delta=1+((a&0x60)<<3)+b[i];i+=1
    elif a<192:
        u=b[i]>>6;count=(a&63)+4;delta=1+((b[i]&63)<<8)+b[i+1];i+=2
    elif a<224:
        u=a&3;count=((a&12)<<6)+b[i+2]+5;delta=1+((a&16)<<12)+(b[i]<<8)+b[i+1];i+=3
    else:
        count=0;u=((a&31)+1)*4 if a<252 else a&3
    out.extend(b[i:i+u]);i+=u
    if count:
        assert delta<=len(out)
        k=len(out)-delta
        if count<=delta:out.extend(out[k:k+count])
        else:out.extend((out[k:]*(1+count//delta))[:count])
    if a>=252:break
 assert len(out)==n,(len(out),n)
 return bytes(out)
def mapdata(g,tag):
 return unpack(g.read(f'maps/{tag}/{tag}.map'))
def word(b,p):return int.from_bytes(b[p:p+2],'little')
def dword(b,p):return int.from_bytes(b[p:p+4],'little')
def names(b):
 assert b[:4]==b'CkMp'
 d={};p=8
 for i in range(dword(b,4)):
    l=b[p];p+=1
    name=b[p:p+l].decode('latin1');p+=l
    d[dword(b,p)]=name;p+=4
 return d,p
def chunks(b,d,p,end=None):
 end=end or len(b)
 while p<end:
    name=d[dword(b,p)];version=word(b,p+4);n=dword(b,p+6)
    yield name,version,p+10,p+10+n
    p+=10+n
 assert p==end
def strings(b):return [k.decode('latin1') for k in re.findall(rb'[\x20-\x7e]{4,}',b)]
