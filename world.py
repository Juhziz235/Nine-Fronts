"""Small WorldBuilder writer. Preserve the terrain, road objects and river data from the EA map."""
from ck import *
import math
from functools import lru_cache
from pathlib import Path

def string(s,wide=False):
    s=s or ''
    return h(len(s))+s.encode('utf-16le' if wide else 'latin1')
def fl(x):return struct.pack('<f',x)
class Original(Ck):
    types={}
    def dic(self,typ):
        p=self.p
        res=super().dic(typ)
        for k in res:
            t=self.b[p+2];self.types[k]=t
            p+=4+([1,4,4][t] if t<3 else 2+word(self.b,p+6)*(2 if t==4 else 1))
        return res
@lru_cache(None)
def originals(g):
    names=['GC_TankGeneral','GC_DemolitionGeneral','GC_AirGeneral','GC_ChemGeneral','GC_NukeGeneral','GC_Stealth']
    sources={tag:Original(g.read(f'maps/{tag}/{tag}.map')) for tag in names}
    actions={}
    for m in sources.values():
        ch={i:(kind,word(m.b,i-6)) for i,j,kind in m.ch}
        for s,k,ps,i in m.actions:
            kind,v=ch[i]
            if k.isdecimal() or kind=='ScriptActionFalse':continue
            actions.setdefault(k,(kind,v,dword(m.b,i),[p for p,x in ps]))
    return sources,actions

def clean_num(x):
    return u(int(x)&0xffffffff)

class World:
    def __init__(self,g,inf):
        self.g=g
        self.infantry=inf
        self.maps,self.opcodes=originals(g)
        self.model=self.maps['GC_TankGeneral']
        self.name='GC_InfantryGeneral' if inf else 'GC_DemolitionGeneral'
        tag='Bridge Busters' if inf else self.name
        raw=g.read(f'Maps/{tag}/{tag}.map')
        assert sha(raw)==('c037b38237f4920889862d2f8802bf90f2a2e9656e054ff5868e78fcd1b29f6b' if inf else '08031090f8ac5466767af3f69558265f36c3afcfee7fe234cb344214a515f6ac')
        self.base=b=Original(raw)
        self.indices={name:i for i,name in b.d.items()}
        self.parts={k:b.b[i-10:j] for k,v,i,j in chunks(b.b,b.d,b.start)}
        self.sides=[s.copy() for s in self.model.sides]
        self.sides[3]['playerFaction']='FactionChinaInfantryGeneral' if inf else 'FactionGLADemolitionGeneral'
        self.sides[3]['playerColor']=0xffff0000 if inf else 0xff00ff00
        self.teams=[dict(teamName='team'+s['playerName'],teamOwner=s['playerName'],teamIsSingleton=1) for s in self.sides]
        self.scripts=[{} for s in self.sides]
        self.buildings=[]
        self.objects=[]
        self.paths=[]
        self.count=0
        self.waypoints={}
        self.source_wp=next(di for k,di,*_ in self.model.obj if di.get('waypointName')=='Player_1_Start')
        self.source_obj=next(di for k,di,*_ in self.model.obj if k=='Tank_ChinaVehicleDozer')
        self.types=Original.types
        b.p=next(i for i,j,n in b.ch if n=='WorldInfo')
        self.world=b.dic('world')
        self.teamtemplate=next(d for d in self.model.teams if d.get('teamUnitType1')=='Tank_ChinaTankBattleMaster')
        self.scriptIndices={s:(i,j) for s,i,j in self.model.sch}
        self.validate=[]
        self.nums={}
        self.foliage={}
        self.sites=[]
        self.preserve()
    def id(self,name):
        if name not in self.indices:self.indices[name]=len(self.indices)+1
        return self.indices[name]
    def chunk(self,key,v,data):
        return u(self.id(key))+h(v)+u(len(data))+data
    def prop(self,k,v):
        t=self.types[k]
        return u((self.id(k)<<8)|t)+(bytes([v]) if not t else clean_num(v) if t<3 else string(v,t==4))
    def dic(self,props):
        return h(len(props))+b''.join(self.prop(k,v) for k,v in props.items())
    def clear_sites(self):
        # Cut back only the vegetation that would clip a new structure or block its exit.
        ini=self.g.ini('Object/'+('InfantryGeneral' if self.infantry else 'DemoGeneral'))
        dimensions={}
        for t,x,y,ang in self.sites:
            if t in dimensions:continue
            src=block(ini,'Object',t)
            def radius(axis):
                n=re.search(r'(?im)^\s*Geometry'+axis+r'Radius\s*=\s*([\d.]+)',src)
                return float(n[1]) if n else 0
            a=radius('Major')
            dimensions[t]=(a,radius('Minor') or a)
        def overlaps(x,y):
            # Clear the parade formation at the eastern ramp and its immediate sight line.
            if self.infantry and 1340<=x<=1432 and 554<=y<=689:return True
            for t,cx,cy,angle in self.sites:
                ma,mi=dimensions[t]
                dx,dy=x-cx,y-cy
                co,si=math.cos(angle),math.sin(angle)
                if abs(dx*co+dy*si)<ma+17 and abs(dy*co-dx*si)<mi+17:return True
            return False
        self.objects=[b for i,b in enumerate(self.objects) if i not in self.foliage or not overlaps(*self.foliage[i])]
        self.foliage.clear()
    def serialize(self):
        self.clear_sites()
        data=u(len(self.sides))
        for idx,side in enumerate(self.sides):
            data+=self.dic(side)
            buildings=self.buildings if idx==3 else []
            data+=u(len(buildings))+b''.join(buildings)
        data+=u(len(self.teams))+b''.join(self.dic(t) for t in self.teams)
        data+=self.chunk('PlayerScriptsList',5,b''.join(self.chunk('ScriptList',1,b''.join(s.values())) for s in self.scripts))
        self.parts['SidesList']=self.chunk('SidesList',3,data)
        self.parts['WorldInfo']=self.chunk('WorldInfo',1,self.dic(dict(weather=0,compression=1,mapName='')))
        self.parts['ObjectsList']=self.chunk('ObjectsList',3,b''.join(self.objects))
        self.parts['WaypointsList']=self.chunk('WaypointsList',1,u(len(self.paths))+b''.join(self.paths))
        name_table=b''.join(bytes([len(n)])+n.encode('latin1')+u(i) for n,i in sorted(self.indices.items(),key=lambda kv:-kv[1]))
        result=b'CkMp'+u(len(self.indices))+name_table+b''.join(self.parts.values())
        c=Ck(result)
        assert len(c.sch)==sum(len(x) for x in self.scripts) and len(c.refs['build'])==len(self.buildings)
        assert len(c.obj)==len(self.objects)
        for k in ('HeightMapData','BlendTileData','PolygonTriggers','GlobalLighting'):
            assert self.parts[k] in result
        return result
    def preserve(self):
        ends={a:b for a,b,k in self.base.ch if k=='Object'}
        for typ,d,x,y,ang,i in self.base.obj:
            if typ=='*Waypoints/Waypoint':continue
            owner=d.get('originalOwner','team')
            if typ in ('SupplyDock','Demo_GLADemoTrap') and 'uniqueID' in d:
                if typ=='Demo_GLADemoTrap' and math.dist((x,y),(310,1383))<525:continue
                self.place(typ,dict(d,objectName=d['uniqueID']),x,y,ang)
            elif owner in ('teamPlyrCivilian','team'):
                if typ.startswith(('Tree','Bush','Palm','Shrub')):self.foliage[len(self.objects)]=(x,y)
                self.objects.append(self.base.b[i-10:ends[i]])
            elif not self.infantry and typ.startswith('Demo_') and owner=='teamAIOpponent':
                self.objects.append(self.base.b[i-10:ends[i]])
            elif not self.infantry and owner.startswith('TEAM-CarBomber'):
                self.unit(typ,x,y,ang,owner='teamPlyrCivilian')
    def place(self,t,d,x,y,angle):
        data=struct.pack('<ffffI',x,y,0,angle,0)+string(t)+self.dic(d)
        self.objects.append(self.chunk('Object',3,data))
    def point(self,name,x,y,path=None):
        assert name not in self.waypoints,name
        self.count+=1
        d=dict(self.source_wp,uniqueID=name,waypointName=name,waypointID=self.count)
        if path:d.update(waypointPathLabel1=path,waypointPathLabel2='',waypointPathLabel3='')
        self.place('*Waypoints/Waypoint',d,x,y,0)
        self.waypoints[name]=(x,y)
        return self.count
    def path(self,name,points):
        tags=[self.point(f'{name} {i}',*p,name) for i,p in enumerate(points)]
        self.paths.extend(u(x)+u(y) for x,y in zip(tags,tags[1:]))
    def unit(self,t,x,y,ang=2.35,owner='teamAIOpponent',uid=None):
        if uid=='Silo':self.sites.append((t,x,y,ang))
        uid=uid or ('NF '+str(len(self.objects)))
        d=dict(self.source_obj,uniqueID=uid,objectName=uid,originalOwner=owner)
        self.place(t,d,x,y,ang)
        return uid
    def build(self,t,x,y,angle=2.35,rebuild=1,ready=True,label=''):
        self.sites.append((t,x,y,angle))
        # WorldBuilder v3 build item: prebuilt, rebuilds, script, health, whiner, sellable, repairable.
        self.buildings.append(string(label)+string(t)+struct.pack('<ffffBi',x,y,0,angle,ready,rebuild)+string('')+u(100)+bytes([1,0,1]))
    def expr(self,args):
        key,*values=args
        kind,ver,idx,types=self.opcodes[key]
        assert len(types)==len(values),(args,types)
        dat=u(idx)+u((self.id(key)<<8)|3)+u(len(types))
        for t,v in zip(types,values):
            dat+=u(t)
            if t==16:dat+=struct.pack('<fff',*v)
            elif isinstance(v,str):dat+=bytes(8)+string(v)
            elif t==1:dat+=u(0)+fl(v)+h(0)
            else:dat+=clean_num(v)+u(0)+h(0)
        return self.chunk(kind,ver,dat)
    def script(self,name,actions,conds=(),*,owner=0,enabled=True,once=True,levels='EMH',sub=False,every=0):
        assert name not in self.scripts[owner],name
        flags=bytes([enabled,once,'E' in levels,'M' in levels,'H' in levels,sub])+u(every)
        tests=conds or [('CONDITION_TRUE',)]
        if isinstance(tests[0],tuple):tests=[tests]
        data=string(name)+bytes(6)+flags
        for branch in tests:
            assert all(self.opcodes[a[0]][0]=='Condition' for a in branch),branch
            data+=self.chunk('OrCondition',1,b''.join(self.expr(a) for a in branch))
        for action in actions:
            assert self.opcodes[action[0]][0]=='ScriptAction',action
            data+=self.expr(action)
        self.scripts[owner][name]=self.chunk('Script',2,data)
    def team(self,name,units,launch,when,priority,home,levels='EMH',maxteams=1):
        t={k:v for k,v in self.teamtemplate.items() if not k.startswith(('teamOn','teamUnit','teamGeneric','teamHome','teamProductionCondition'))}
        t.update(teamName=name,teamExecutesActionsOnCreate=1,teamOnCreateScript=launch,teamProductionPriority=priority,
                 teamProductionCondition=when,teamHome=home,teamMaxInstances=maxteams,teamIsAIRecruitable=0)
        for i in range(1,8):
            if i<=len(units):
                kind,number=units[i-1]
                t['teamUnitType'+str(i)]=kind
            else:number=0
            t['teamUnitMinCount'+str(i)]=t['teamUnitMaxCount'+str(i)]=number
        self.teams.append(t)
    def staticteam(self,name):
        self.teams.append(dict(teamName=name,teamOwner='AIOpponent',teamIsSingleton=1))

