"""Nine Fronts, original challenge layouts and production plans, using EA's WorldBuilder actions."""
from world import *
AI='AIOpponent'
P='ThePlayer'
TEAM='<This Team>'
def timer(k,t):return ('SET_MILLISECOND_TIMER',k,float(t))
def elapsed(k):return ('TIMER_EXPIRED',k)
def enable(n):return ('ENABLE_SCRIPT',n)
def voice(w,n):return ('SPEECH_PLAY','Taunts_'+('Infantry' if w.infantry else 'Demo')+f'{n:03}',0)
def endgame(w):
    # Keep the official US, China and GLA score/cheer sequences. Use a short timed fallback
    # for both final lines so a missing audio event in any language cannot block victory.
    for side,names,track,fail in [
        ('USA',['America','AmericaLaserGeneral','AmericaSuperWeaponGeneral','AmericaAirForceGeneral'],'End_USA','End_USA_Failure'),
        ('China',['China','ChinaTankGeneral','ChinaInfantryGeneral','ChinaNukeGeneral','Boss'],'End_Chi','End_Chi_Failure'),
        ('GLA',['GLA','GLAStealthGeneral','GLADemolitionGeneral','GLAToxinGeneral'],'End_GLA','End_GLA_Failure')]:
        win='Win '+side
        loss='Lose '+side
        w.script('Win_Loss_Enable - '+side,[enable(win),enable(loss)],[[('SKIRMISH_PLAYER_FACTION',P,n)]for n in names])
        for victory in [True,False]:
            start=win if victory else loss
            other=loss if victory else win
            cond=('PLAYER_ALL_BUILDFACILITIES_DESTROYED',AI) if victory else ('PLAYER_ALL_DESTROYED',P)
            stop=[('DISABLE_SCRIPT',other),('SET_FLAG','Over',1),('MUSIC_SET_TRACK',track if victory else fail,1,1),
                  ('PLAYER_RELATES_PLAYER',AI,P,1),('PLAYER_RELATES_PLAYER',P,AI,1),('TEAM_STOP','teamAIOpponent'),
                  ('TEAM_STOP','teamThePlayer'),('IDLE_ALL_UNITS',),('DISABLE_INPUT',),('CAMERA_LETTERBOX_BEGIN',),
                  voice(w, (85 if w.infantry else 83) if victory else (90 if w.infantry else 88)),
                  timer('Closing',5.8),enable(start+' audio')]
            w.script(start,stop,[cond],enabled=False)
            fin=[('CAMERA_FADE_MULTIPLY',1.,0.,100,500,500),('MUSIC_SET_TRACK','Silence',1,1)]
            if victory:
                i,j=w.scriptIndices['END_Audio_'+side]
                cue=next(v[0][1] for s,k,v,a in w.model.actions if k=='SPEECH_PLAY' and i<a<j)
                a=[('SPEECH_PLAY',cue,0),('PLAYER_KILL',AI)]
                fin+=[('VICTORY',)]
            else:
                a=[('SOUND_SET_VOLUME',25.)];fin+=[('DEFEAT',)]
            w.script(start+' audio',a+[timer('Fade',2.4),enable(start+' final')],[elapsed('Closing')],enabled=False)
            w.script(start+' final',fin,[elapsed('Fade')],enabled=False)
def score(w):
    # Music streams loop natively. Leave the opening stream running through the handoff.
    if not w.infantry:
        assert re.search(r'(?im)^MusicTrack\s+Game_GLA_11\b',w.g.ini('Music'))
        w.script('Opening score',[('MUSIC_SET_TRACK','Game_GLA_11',1,1)],[elapsed('Pan'),('FLAG','Over',0)])
        return
    # Match the Tank challenge, with a timer for devices that omit completion events.
    tracks=[('Game_CHI_08',225),('Game_CHI_07',207),('Game_CHI_10',248)]
    for track,_ in tracks:
        assert re.search(r'(?im)^MusicTrack\s+'+track+r'\b',w.g.ini('Music'))
    def play(i):
        track,duration=tracks[i]
        return [('MUSIC_SET_TRACK',track,1,1),('SET_COUNTER','Score cue',i+1),timer('Score limit',duration+4)]
    w.script('Opening score',play(0),[elapsed('Pan'),('FLAG','Over',0)])
    for i,(track,_) in enumerate(tracks):
        active=[('COUNTER','Score cue',2,i+1),('FLAG','Over',0)]
        w.script('After '+track,play((i+1)%3),
                 [active+[('MUSIC_TRACK_HAS_COMPLETED',track,1)],active+[elapsed('Score limit')]],once=False,every=1)

INTRO=26.2
def introduction(w):
    f=w.infantry
    camera=lambda at,z,look:('SETUP_CAMERA',at,z,1.,look)
    glide=lambda at,t:('MOVE_CAMERA_TO',at,t,0.,1.0,1.3)
    first=camera('General',1.03,'Front') if f else camera('Field',.95,'Crossing')
    scene=[('DISABLE_INPUT',),('CAMERA_LETTERBOX_BEGIN',),('MAP_REVEAL_ALL_PERM',P),
           first,('SET_FLAG','Over',0),('MUSIC_SET_VOLUME',78.),('SOUND_SET_VOLUME',72.)]
    def shot(name,t,*actions):
        scene.append(timer(name,t))
        w.script('CINE '+name,list(actions),[elapsed(name)],enabled=False)
        scene.append(enable('CINE '+name))
    # Each shot runs on a clock. Missing local audio cannot strand the player in letterbox.
    w.staticteam('Cast')
    if f:
        w.point('Ranks',1396,625)
        w.point('Ramp',1324,723)
        w.point('Span',1230,760)
        w.point('Turn',1120,795)
        w.point('Far road',974,891)
        w.point('East fort',1630,1127)
        for row in range(6):
            for col in range(4):
                kind='MiniGunner' if col in (0,2) else 'TankHunter'
                w.unit('Infa_ChinaInfantry'+kind,1360+col*15,687-row*15,1.94,'Cast')
        shot('Pan',.7,glide('Ranks',6.2),('CAMERA_MOD_LOOK_TOWARD','Ramp'),voice(w,97))
        shot('Parade',4.3,voice(w,16))
        shot('Pass',7.2,camera('Ramp',.72,'Ranks'),('ROTATE_CAMERA',.105,3.5,1.,.8))
        shot('Advance',11.,voice(w,6),('MOVE_TEAM_TO','Cast','Far road'))
        shot('Bridge',11.9,camera('Ramp',.84,'Turn'),glide('Span',5.0),('CAMERA_MOD_LOOK_TOWARD','Turn'))
        shot('Wave',16.9,voice(w,98))
        shot('Reserves',18.2,camera('East fort',.95,'Ford'),('ROTATE_CAMERA',-.13,3.8,.9,.9))
    else:
        w.point('Field',1540,1930)
        w.point('Crossing',1650,2090)
        w.point('Fuse',1600,2000)
        w.point('Silo view',2223,344)
        w.point('Motor pool',2040,444)
        w.point('Motor exit',1890,590)
        # The demonstration is on an empty patch of desert, away from real traps, roads and resources.
        w.unit('ConvoyTruck01',1430,2068,-.38,'Cast','Decoy truck')
        for j,(x,y) in enumerate([(1521,1959),(1600,2000),(1679,2041)]):
            w.unit('Demo_GLADemoTrap',x,y,0.,'Cast','Charge '+str(j))
        for j in range(3):
            w.unit('Demo_GLA'+('VehicleBombTruck' if j==1 else 'VehicleQuadCannon'),2189+40*j,444,2.56,'Cast')
        shot('Pan',.7,voice(w,95),glide('Fuse',6.4),('CAMERA_MOD_LOOK_TOWARD','Crossing'),
             ('MOVE_NAMED_UNIT_TO','Decoy truck','Fuse'))
        shot('Tripwire',7.4,camera('Fuse',.84,'Crossing'),('ROTATE_CAMERA',-.14,6.4,1.,1.),('NAMED_KILL','Charge 0'))
        shot('Trap',8.8,voice(w,96))
        shot('Spark',9.4,('NAMED_KILL','Charge 1'))
        shot('Blast',11.4,('NAMED_KILL','Charge 2'))
        shot('Convoy',14.7,camera('Silo view',.96,'Motor pool'),('MOVE_TEAM_TO','Cast','Motor exit'))
        shot('Tricks',15.25,voice(w,97),glide('Motor pool',6.2),('CAMERA_MOD_LOOK_TOWARD','Motor exit'))
    shot('Return',22.4,('CAMERA_MOTION_BLUR_JUMP','Player_1_Start',1),('SPEECH_PLAY','ZoomFX',1))
    shot('Home',22.9,('RESET_CAMERA','Player_1_Start',2.0,.4,.6),('TEAM_DELETE','Cast'))
    shot('Release',INTRO,('MAP_REVEAL_ALL_UNDO_PERM',P),('CAMERA_LETTERBOX_END',),('ENABLE_INPUT',),
         ('AUDIO_RESTORE_VOLUME_ALL_TYPE',),('SET_FLAG','Ready',1))
    w.script('CINE Camera start',scene)
    w.script('Economy', [('WAREHOUSE_SET_VALUE',di['uniqueID'],58000 if x<800 else 85000)
              for k,di,x,y,a,i in w.base.obj if k=='SupplyDock'])
def infantry_layout(w):
    w.point('Player_1_Start',327,1500)
    w.point('General',1520,277)
    w.point('Front',1321,625)
    w.point('Bridge',1042,849)
    w.point('Pump',345,1135)
    w.point('Ford',1580,1180)
    w.point('West',1040,253)
    w.point('Reserve',1478,525)
    w.point('Village',895,816)
    w.point('Diesel',498,1494)
    w.path('Center',[(1398,586),(1328,720),(1152,786),(921,922),(812,1113),(681,1284),(498,1450)])
    w.path('Oil',[(1077,271),(952,240),(721,192),(445,352),(266,650),(157,885),(280,1100)])
    w.path('Island',[(1604,844),(1590,1220),(1390,1293),(1310,1370),(1168,1460),(924,1433),(560,1518)])
    w.path('College',[(1405,600),(1305,731),(1127,797),(958,883)])
    # The two production courtyards open north and west. Neither exit faces the depot.
    for suffix,x,y,ang,rep in [
        ('CommandCenter',1702,219,2.45,0),('SupplyCenter',1680,600,2.2,1),
        ('PowerPlant',1827,465,2.7,2),('PowerPlant',1810,342,2.8,1),('PowerPlant',1801,90,2.7,1),
        ('PowerPlant',1335,105,1.6,2),('PowerPlant',1224,107,1.6,1),('PowerPlant',1110,119,1.55,0),
        ('Barracks',1396,467,2.15,1),('Barracks',1629,954,1.8,1),
        ('WarFactory',1447,253,2.95,1),('PropagandaCenter',1641,416,2.45,1),
        ('InternetCenter',1538,94,2.0,0),('SpeakerTower',1328,356,2.55,1),
        ('SpeakerTower',1582,1060,2.,0),('Bunker',1262,585,2.6,0),
        ('Bunker',1068,336,3.,0),('Bunker',1643,1168,2.9,0),
        ('GattlingCannon',1258,461,2.6,1),('GattlingCannon',1491,627,2.,1),
        ('GattlingCannon',1743,1095,2.1,0),('GattlingCannon',1000,164,3.,0),
        ('GattlingCannon',1800,725,1.5,0),('GattlingCannon',1565,329,2.1,0)]:
        label='Fort '+str(x) if suffix=='Bunker' else ''
        w.build('Infa_China'+suffix,x,y,ang,rep,label=label)
    w.unit('Infa_ChinaNuclearMissileLauncher',1181,452,2.35,uid='Silo')
    for x,y in [(1545,484),(1316,248)]:w.unit('Infa_ChinaVehicleDozer',x,y)
    for x,y in [(1588,631),(1665,719)]:w.unit('Infa_ChinaVehicleSupplyTruck',x,y)
    for x,y in [(1436,143),(1486,154),(1545,160)]:w.unit('Infa_ChinaInfantryHacker',x,y)
    for k,x,y in [('VehicleListeningOutpost',1114,257),('VehicleListeningOutpost',1556,1060),('TankDragon',1342,594)]:
        w.unit('Infa_China'+k,x,y)
    # WorldBuilder infantry garrison orders. Empty bunkers can also be reclaimed after a clearance.
    for i,(x,y) in enumerate([(1262,585),(1068,336),(1643,1168)]):
        group='Garrison '+str(i)
        w.staticteam(group)
        for j in range(4):
            w.unit('Infa_ChinaInfantry'+('MiniGunner' if j%2==0 else 'TankHunter'),x+53,y-23+14*j,2.48,group)
        w.script('Shelter '+str(i),[('TEAM_ENTER_NAMED',group,'Fort '+str(x))],levels='EMH' if i==0 else 'MH')
    # Sandbagged courtyard, clear approaches at both ends. Leave the center refinery neutral.
    for x,y,a,n in [(1088,604,0.,4),(990,335,1.57,3),(1724,1183,0.,4)]:
        for i in range(n):w.unit('ChinaWall',x+23*i*math.cos(a),y+23*i*math.sin(a),a)
def demo_layout(w):
    w.point('Player_1_Start',310,1383)
    w.point('General',2223,435)
    w.point('Front',1838,975)
    w.point('Bridge',1698,1454)
    w.point('Pump',242,1578)
    w.point('Ford',1751,1355)
    w.point('West',1162,239)
    w.point('Reserve',1820,549)
    w.point('Village',1291,1710)
    w.point('Diesel',593,1036)
    w.path('Center',[(1807,743),(1705,1230),(1740,1398),(1612,1595),(1244,1730),(942,2072),(822,2134),(524,1870),(458,1531)])
    w.path('South',[(1490,344),(1118,204),(1028,196),(750,198),(511,572),(352,961),(373,1224)])
    w.path('Supply',[(1810,776),(1685,1243),(1736,1395),(1620,1583),(1418,2006),(966,2354),(566,2384),(231,2092),(195,1716)])
    w.path('East',[(1920,707),(1721,1234),(1741,1393),(1622,1602),(1289,1785)])
    # Repair EA's missing GC_Demo definitions in the original main base and commission its factories.
    for idx,(p,typ) in enumerate(w.base.refs['build'][:28]):
        x,y,z,a,ready=struct.unpack_from('<ffffB',w.base.b,p+2+len(typ))
        typ=typ.removeprefix('GC_')
        if idx==27:
            w.unit(typ,x,y,a,uid='Silo')
        elif idx<=5 or ready or idx in (14,16):
            w.build(typ,x,y,a,0 if idx==0 else 1,True,'STRUCTURE-AIOpponent-CC' if idx==0 else '')
    # The second depot on EA's northern plateau feeds a light outpost. It is reachable by the bypass.
    for t,x,y,a,r in [('GLASupplyStash',2350,2772,0.,0),('GLABarracks',2192,2690,-2.67,0),
                      ('GLATunnelNetwork',2010,2660,-2.6,0),('GLATunnelNetwork',1488,1068,2.4,1),
                      ('GLAStingerSite',2304,2955,-2.,0),('GLAStingerSite',1308,244,3.,0)]:
        w.build('Demo_'+t,x,y,a,r)
    for x,y in [(2375,438),(1820,373),(2445,2770),(2442,2715),(2467,2845),(1614,291),(1603,324),(1665,232)]:
        w.unit('Demo_GLAInfantryWorker',x,y)
    for x,y in [(2400,1125),(2370,1161)]:
        w.unit('Demo_GLAVehicleBattleBus',x,y)
    for x,y in [(2112,2768),(1156,311),(1770,1271)]:w.unit('Demo_GLAVehicleQuadCannon',x,y)
    traps=[di['uniqueID'] for n,di,x,y,a,i in w.base.obj if n=='Demo_GLADemoTrap' and math.dist((x,y),(310,1383))>=525]
    for diff,step in [('E',3),('M',2)]:
        remove=[('NAMED_DELETE',t) for j,t in enumerate(traps) if j%step]
        for n in range(0,len(remove),18):w.script('Thin minefield '+diff+str(n),remove[n:n+18],levels=diff)


def challenge_ai(w):
    f=w.infantry
    s=w.script
    # Reserve formations are built by the regular AI. Use a formation timer, never a recurring spawn.
    def formation(name,units,road,first,cooldown,priority,level,defend=None):
        pre='Infa_China' if f else 'Demo_GLA'
        firstname='Train '+name
        order='Send '+name
        start='Begin '+name
        route='March '+name
        home='Reserve'
        s(firstname,[timer(name,first)],owner=3,levels=level)
        s('Ready '+name,[('NO_OP',)],[elapsed(name),('FLAG','Over',0)],owner=3,levels=level,sub=True,once=False)
        s(start,[timer(name,cooldown),('TEAM_EXECUTE_SEQUENTIAL_SCRIPT',TEAM,route)],owner=3,sub=True,once=False)
        go=[('TEAM_GUARD_POSITION',TEAM,defend)] if defend else [('TEAM_FOLLOW_WAYPOINTS',TEAM,road,1),('TEAM_HUNT',TEAM)]
        s(route,go,owner=3,sub=True,once=False)
        w.team(order,[(pre+k,num) for k,num in units if num],start,'Ready '+name,priority,home)
    def at(name,delay,actions,levels='EMH',owner=0):
        s(name+' timer',[timer(name,delay)],levels=levels,owner=owner)
        s(name,actions,[elapsed(name),('FLAG','Over',0)],levels=levels,owner=owner)
    s('Settle at base',[('PLAYER_DISABLE_BASE_CONSTRUCTION',AI),('PLAYER_DISABLE_UNIT_CONSTRUCTION',AI)],owner=3)
    powers=['SuperweaponNeutronMissile','Infa_SuperweaponInfantryParadrop','SuperweaponArtilleryBarrage'] if f else ['SuperweaponScudStorm','SuperweaponRebelAmbush']
    w.script('Silo standby',[('NAMED_STOP_SPECIAL_POWER_COUNTDOWN','Silo',powers[0])])
    for i,level in enumerate('EMH'):
        begin=(166,111,65)[i]+INTRO-10.2
        start=(405,214,100)[i]+INTRO-10.2
        if not f:start+=90  # Delay only Juhziz's first arming. Keep the stock 5-minute reload.
        s('Opening funds '+level,[('PLAYER_SET_MONEY',P,(16000,13000,10000)[i]),('PLAYER_SET_MONEY',AI,(24000,30000,36000)[i])],levels=level)
        at('Enable '+level,begin,[('PLAYER_ENABLE_BASE_CONSTRUCTION',AI),('PLAYER_ENABLE_UNIT_CONSTRUCTION',AI)],level,3)
        at('Arm '+level,start,[('NAMED_START_SPECIAL_POWER_COUNTDOWN','Silo',powers[0]),('SET_FLAG','Armed',1)],level)
        grants=(['Infa_SCIENCE_InfantryParadrop'+str(j) for j in range(1,i+2)]+['SCIENCE_ArtilleryBarrage1'] if f else
                ['SCIENCE_RebelAmbush'+str(j) for j in range(1,i+2)]+['SCIENCE_ScudLauncher'])
        at('General points '+level,begin+22,[('PLAYER_GRANT_SCIENCE',AI,k) for k in grants],level)
        # Separate mobilisation, flanking and siege clocks. Permit a new team after the old one is lost.
        k=level+' '
        cd=(105,80,52)[i]
        if f:
            formation(k+'Vanguard',[('InfantryMiniGunner',3+i),('InfantryTankHunter',1+i)],'Center',begin,cd,110,level)
            formation(k+'Flame',[('TankDragon',1+int(i==2))],'Oil',begin+39,cd+42,104,level)
            formation(k+'Infiltration',[('VehicleListeningOutpost',1),('InfantryMiniGunner',2+i)],'Island',begin+68,cd+55,108,level)
            formation(k+'Relief',[('InfantryMiniGunner',2),('InfantryTankHunter',2)],'College',begin+32,cd+18,98,level,'Village')
            formation(k+'Crawler',[('VehicleTroopCrawler',1),('VehicleListeningOutpost',i//2)],'Center',begin+115,cd+75,112,level)
            formation(k+'Fire support',[('VehicleInfernoCannon',1+i//2),('InfantryTankHunter',2)],'Island',begin+190,cd+95,119,level)
            if i:
                formation(k+'Oil guards',[('InfantryMiniGunner',2+i),('InfantryTankHunter',i)],'Oil',begin+95,cd+37,107,level)
                formation(k+'Outpost',[('VehicleListeningOutpost',1)],'Center',begin+82,cd,115,level)
            if i==2:formation(k+'Escort',[('TankECM',1),('VehicleTroopCrawler',1)],'Center',begin+201,cd+94,111,level)
        else:
            # EA's original bike attack and mixed rocket/quad/SCUD group, with the correct owners and separate paths.
            formation(k+'Bikes',[('VehicleCombatBike',(2,3,5)[i])],'South',begin,cd,118,level)
            formation(k+'Foot',[('InfantryRebel',2+i),('InfantryTunnelDefender',2+i)],'Center',begin+25,cd,112,level)
            formation(k+'Escort',[('VehicleQuadCannon',1+i//2),('TankScorpion',1+i)],'Supply',begin+66,cd+39,114,level)
            formation(k+'Lookout',[('InfantryTunnelDefender',2),('InfantryRebel',2)],'East',begin+45,cd+55,101,level,'Ford')
            formation(k+'Convoy',[('VehicleBombTruck',1),('VehicleQuadCannon',1)],'South',begin+137,cd+92,115,level)
            formation(k+'Siege',[('InfantryTunnelDefender',2+i),('VehicleQuadCannon',1+i//2),('VehicleScudLauncher',1)],'Center',begin+190,cd+130,126,level)
            if i:
                formation(k+'TNT',[('InfantryTerrorist',i+1),('InfantryRebel',i+2)],'Supply',begin+90,cd+48,110,level)
                formation(k+'Rockets',[('VehicleRocketBuggy',i),('TankScorpion',1)],'South',begin+222,cd+69,114,level)
            if i==2:formation(k+'Sappers',[('VehicleCombatBike',3),('VehicleQuadCannon',1)],'Center',begin+155,cd+85,116,level)
        at('First warning '+level,begin+28,[voice(w,13)],level)
        at('Second warning '+level,begin+141,[voice(w,79 if f else 12)],level)
        for j,up in enumerate(['Upgrade_ChinaChainGuns','Upgrade_ChinaBlackNapalm'] if f else ['Upgrade_GLAScorpionRocket','Upgrade_GLAAPBullets','Demo_Upgrade_GLADemoTrapHighExplosiveBomb','Demo_Upgrade_SuicideBomb']):
            at('Workshop '+level+str(j),begin+30+72*j,[('AI_PLAYER_BUILD_UPGRADE','<This Player>',up)],level,3)
    # EA stock missions replenish cash below a threshold. Keep the supply routes worth raiding.
    s('Reserves',[('PLAYER_GIVE_MONEY',AI,4500),timer('Relief',65)],[('PLAYER_HAS_CREDITS',1400,4,AI),elapsed('Relief'),('FLAG','Over',0)],owner=3,once=False,every=7)
    s('Relief timer',[timer('Relief',160+INTRO-10.2)],owner=3)
    for i,p in enumerate(powers):
        acts=[('SKIRMISH_FIRE_SPECIAL_POWER_AT_MOST_COST',AI,p)]
        if i==1:acts.insert(0,voice(w,4 if f else 52))
        tests=[('SKIRMISH_SPECIAL_POWER_READY',AI,p),('FLAG','Over',0)]
        if i==0:tests.append(('FLAG','Armed',1))
        else:tests.append(elapsed('Air window'))
        s('Use '+str(i),acts,tests,owner=3,once=False,every=9,levels='MH' if i>1 else 'EMH')
    s('Powers ready',[timer('Air window',256+INTRO-10.2)],owner=3)
    s('Captured oil',[voice(w,44 if f else 41)],[('PLAYER_HAS_OBJECT_COMPARISON',P,4,0,'TechOilDerrick'),('FLAG','Over',0)])
    s('Counterattack',[voice(w,48 if f else 37)],[('PLAYER_DESTROYED_N_BUILDINGS_PLAYER',P,3,AI),('FLAG','Over',0)])
    s('Silo down',[voice(w,82)],[('NAMED_DESTROYED','Silo'),('FLAG','Over',0)])
def build_world(g,inf):
    w=World(g,inf)
    (infantry_layout if inf else demo_layout)(w)
    introduction(w)
    endgame(w)
    score(w)
    challenge_ai(w)
    return w
if __name__=='__main__':
    g=Game(STEAM)
    for x in [True,False]:
        w=build_world(g,x)
        raw=w.serialize()
        m=Ck(raw)
        print(w.name,len(raw),len(m.obj),len(m.teams),len(m.sch),len(m.actions))

