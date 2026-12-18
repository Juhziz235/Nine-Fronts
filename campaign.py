from ck import *

tags=['GC_AirGeneral','GC_ChemGeneral','GC_NukeGeneral','GC_SuperWeaponsGeneral','GC_TankGeneral','GC_LaserGeneral','GC_Stealth','GC_InfantryGeneral','GC_DemolitionGeneral','GC_ChinaBoss']
def routes(text):
    campaigns=list(re.finditer(r'(?ims)^Campaign CHALLENGE_(\d+)\b.*?^END\b',text))
    assert len(campaigns)==9
    order={}
    for match in campaigns:
        player=int(match[1])
        seq=[int(t) for t in re.findall(r'(?i)GeneralName\s+GUI:BioNameEntry_Pos(\d+)',match[0])]
        assert seq.pop()==9
        assert set(seq)==set(range(7))-{player},(player,seq)
        if player==7:seq=[i for i in seq if i!=1]+[1,8]
        elif player==8:seq.append(7)
        else:seq.extend([7,8])
        order[player]=seq+[9]
    order[9]=[0,1,2,3,4,5,6,7,8]
    for player,seq in order.items():
        assert len(seq)==9 and sorted(seq)==[i for i in range(10) if i!=player]
        if player!=9:assert seq[-1]==9
    def make(player):
        if player!=9:
            header=campaigns[player][0].split('  Mission Mission01')[0]
        else:
            header=f'Campaign CHALLENGE_9\n  CampaignNameLabel CAMPAIGN:CHALLENGE_9\n  FirstMission Mission01\n  IsChallengeCampaign yes\n  PlayerFaction FactionBossGeneral\n'
        assert 'IsChallengeCampaign' in header and 'Mission02' not in header
        for n,target in enumerate(order[player],1):
            tag='GC_NFLeang' if target==9 else tags[target]
            header+=(f'  Mission Mission{n:02}\n    Map Maps\\{tag}\\{tag}.map\n    GeneralName GUI:BioNameEntry_Pos{target}\n    IntroMovie GeneralsChallengeBackground\n')
            if n<9:header+=f'    NextMission Mission{n+1:02}\n'
            header+='  END\n'
        return header+'END'
    for i in reversed(range(9)):
        match=campaigns[i]
        text=text[:match.start()]+make(i)+('\n\n'+make(9) if i==8 else '')+text[match.end():]
    return text,order

def field(s):return h(len(s))+s.encode('ascii')
def add_boss(m,objects):
    for sc,k,ps,i in m.actions:
        if k!='SKIRMISH_PLAYER_FACTION' or (46,'China') not in ps:continue
        start,end=next((a-10,b) for a,b,kind in m.ch if kind=='OrCondition' and a<i<b)
        chunk=m.b[start:end]
        old=field('China')
        assert chunk.count(old)==1
        pos=chunk.index(old)
        # Rebuild the two nested chunk sizes in a new OR branch, leaving the existing branch untouched.
        clone=bytearray(chunk)
        for p in (6,i-start-4):
            clone[p:p+4]=u(dword(chunk,p)-1)
        clone[pos:pos+len(old)]=field('Boss')
        m.repl[start]=(len(chunk),chunk+clone)
    actions={i:j for i,j,nm in m.ch if nm=='ScriptAction'}
    seen=set()
    for sc,k,ps,i in m.actions:
        if k!='OBJECTLIST_ADDOBJECTTYPE':continue
        typ=ps[1][1];lst=ps[0][1]
        if not isinstance(typ,str):continue
        begin=i-10;raw=m.b[begin:actions[i]]
        bare=re.sub(r'^(?:\w+?_)?(?:China|GLA|America)','',typ)
        boss=objects.get(('boss_'+bare).lower())
        targets=[typ]
        if boss and (sc,lst,boss) not in seen:
            targets.append(boss);seen.add((sc,lst,boss))
        if targets==[typ]:continue
        x=b''
        for tgt in dict.fromkeys(targets):
            assert field(typ) in raw
            new=raw.replace(field(typ),field(tgt))
            x+=new[:6]+u(len(new)-10)+new[10:]
        m.repl[begin]=(len(raw),x)

from encounters import build_world
def compile_maps(g,items):
    cache=g.read('Maps/MapCache.ini').decode('latin1').replace('\r','')
    objects={}
    for name in g.find(r'^data\\ini\\object\\.*\.ini$'):
        for obj in re.findall(r'(?im)^[ \t]*(?:Object|ObjectReskin|ChildObject|ReskinObject)[ \t]+([\w./-]+)',g.read(name).decode('latin1')):
            objects[obj.lower()]=obj
    def blockcache(name):
        key=name.lower().replace('_','_5F').replace(' ','_20')
        pattern=r'(?ims)^MapCache maps_5C'+key+'_5C'+key+r'_2Emap\b.*?^END\b'
        m=re.search(pattern,cache)
        return m[0] if m else None
    def index(tag,raw,model,base=None):
        nonlocal cache
        key=tag.lower().replace('_','_5F')
        old=blockcache(tag)
        crc=0
        for x in raw:crc=((crc<<1)+x+(crc>>31))&0xffffffff
        if base:
            x,y=base.waypoints['Player_1_Start']
            w,h,b=struct.unpack_from('<3I',base.base.b,base.base.start+10)
            entry=f'MapCache maps_5C{key}_5C{key}_2Emap\n  fileSize = {len(raw)}\n  fileCRC = {crc}\n  timestampLo = 1458870064\n  timestampHi = 29585265\n  isOfficial = yes\n  isMultiplayer = no\n  numPlayers = 1\n  extentMin = X:0.00 Y:0.00 Z:0.00\n  extentMax = X:{(w-2*b)*10:.2f} Y:{(h-2*b)*10:.2f} Z:0.00\n  nameLookupTag = \n  InitialCameraPosition = X:0.00 Y:0.00 Z:0.00\n  Player_1_Start = X:{x:.2f} Y:{y:.2f} Z:0.00\n'
            for n,di,X,Y,a,i in base.base.obj:
                if n.startswith('Tech') or n.startswith('Supply'):
                    typ='techPosition' if n.startswith('Tech') else 'supplyPosition'
                    entry+=f'  {typ} = X:{X:.2f} Y:{Y:.2f} Z:0.00\n'
            entry+='END'
        else:
            entry=re.sub(r'fileSize = \d+',f'fileSize = {len(raw)}',model)
            entry=re.sub(r'fileCRC = \d+',f'fileCRC = {crc}',entry)
            entry='MapCache maps_5C'+key+'_5C'+key+'_2Emap\n'+entry.split('\n',1)[1]
        if old:cache=cache.replace(old,entry)
        else:cache=cache.rstrip()+'\n\n'+entry+'\n'
        items[f'Maps/{tag}/{tag}.map']=raw
    for tag in tags[:7]:
        m=Ck(g.read(f'Maps/{tag}/{tag}.map'))
        add_boss(m,objects)
        out=m.save()
        c=Ck(out)
        assert any(k=='SKIRMISH_PLAYER_FACTION' and 'win_loss_enable - china' in sc.lower() and (46,'Boss') in p for sc,k,p,_ in c.actions)
        index(tag,out,blockcache(tag))
    # Save games before the last mission store the original file path separately from the stage.
    index('GC_NFLeang',g.read('Maps/GC_ChinaBoss/GC_ChinaBoss.map'),blockcache('GC_ChinaBoss'))
    items['Maps/GC_NFLeang/map.ini']=g.read('Maps/GC_ChinaBoss/map.ini')
    for inf in (True,False):
        world=build_world(g,inf)
        raw=world.serialize()
        c=Ck(raw)
        missing={v for k,lst in c.refs.items() if k=='build' or str(k).startswith('team.teamUnitType') for i,v in lst if v.lower() not in objects}
        assert not missing,missing
        for s,k,p,i in c.actions:
            if k=='SPEECH_PLAY':
                assert re.search(r'(?im)^DialogEvent[ \t]+'+re.escape(p[0][1])+r'\b',g.ini('speech'))
        index(world.name,raw,None,world)
        if inf:
            index('GC_ChinaBoss',raw,None,world)
            items['Maps/GC_ChinaBoss/map.ini']=b'; Stage seven checkpoint alias.\r\n'
        print(world.name,len(c.obj),'objects',len(c.teams),'teams',len(c.sch),'scripts')
    items['Maps/MapCache.ini']=cache.replace('\n','\r\n').encode('latin1')

