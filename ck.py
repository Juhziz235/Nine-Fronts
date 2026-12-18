from maps import *
def h(x):return struct.pack('<H',x)
def u(x):return struct.pack('<I',x)
class Ck:
 def __init__(self,raw):
    self.b=b=unpack(raw);self.d,self.start=names(b)
    self.refs=defaultdict(list);self.obj=[];self.sides=[];self.teams=[];self.actions=[];self.sch=[];self.ch=[];self.repl={};self.script=''
    self.walk(self.start,len(b))
 def int(self,n=4):
    p=self.p;self.p+=n
    return int.from_bytes(self.b[p:p+n],'little')
 def st(self,typ='',wide=False):
    p=self.p;n=self.int(2)*(2 if wide else 1)
    q=self.p;self.p+=n
    val=self.b[q:q+n].decode('utf-16-le' if wide else 'latin1')
    if typ and val:self.refs[typ].append((p,val))
    return val
 def dic(self,typ):
    di={}
    for _ in range(self.int(2)):
        raw=self.int();t=raw&255;k=self.d[raw>>8]
        if t<3:val=self.int(1 if t==0 else 4)
        else:
            assert t in [3,4],(self.p,k,t)
            val=self.st(typ+'.'+k,t==4)
        di[k]=val
    return di
 def walk(self,p,end):
    for nm,v,i,j in chunks(self.b,self.d,p,end):
        self.ch.append((i,j,nm))
        self.p=i
        if nm=='SidesList':
            for _ in range(self.int()):
                self.sides.append(self.dic('side'))
                for _ in range(self.int()):
                    self.st('buildname');self.st('build');self.p+=21
                    if v>=3:self.st('buildscript');self.p+=7
            if v>=2:
                for _ in range(self.int()):self.teams.append(self.dic('team'))
        elif nm=='Object':
            x,y,z,a,flag=struct.unpack_from('<ffffI',self.b,i);self.p+=20
            name=self.st('obj');di=self.dic('unit');self.obj.append((name,di,x,y,a,i))
        elif nm=='ScriptGroup':
            self.st('group');self.p+=1+(v>=2)
        elif nm=='Script':
            self.script=self.st('script');self.sch.append((self.script,i,j))
            for _ in range(3):self.st()
            self.p+=6+4*(v>=2)
        elif nm in ['Condition','ScriptAction','ScriptActionFalse','ScriptActionTrue']:
            idx=self.int();key=self.d[self.int()>>8] if v>=(4 if nm=='Condition' else 2) else str(idx)
            ps=[]
            for _ in range(self.int()):
                t=self.int()
                if t==16:
                    val=struct.unpack_from('<fff',self.b,self.p);self.p+=12
                else:
                    num=self.int();f=self.int();val=self.st(t)
                    if not val:val=num if t!=1 else struct.unpack('<f',u(f))[0]
                ps.append((t,val))
            self.actions.append((self.script,key,ps,i))
        elif nm not in ['ObjectsList','ScriptList','PlayerScriptsList','OrCondition']:
            continue
        if nm in ['Object','Condition','ScriptAction','ScriptActionFalse','ScriptActionTrue']:
            assert self.p==j,(nm,v,j,self.p,j-self.p)
        if self.p<j:self.walk(self.p,j)
        else:assert self.p==j,(nm,v,j,self.p)
 def replace(self,typ,lookup):
    for p,name in self.refs[typ]:
        new=lookup.get(name,name)
        if new!=name:
            x=new.encode('latin1');self.repl[p]=(2+len(name),h(len(x))+x)
 def save(self):
    b=self.b;ed=self.repl.copy()
    for i,j,nm in self.ch:
        delta=sum(len(x)-n for p,(n,x) in self.repl.items() if i<=p<j)
        if delta:ed[i-4]=(4,u(j-i+delta))
    out=[];k=0
    for p,(n,x) in sorted(ed.items()):
        assert p>=k
        out.extend((b[k:p],x));k=p+n
    out.append(b[k:]);return b''.join(out)
