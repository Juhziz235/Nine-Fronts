from campaign import *
from csf import *
from restore import technology
from language import localize
import json
g=Game(STEAM)
ini={};items={}
def clean(t):return t.replace('\r','')
def load(n):
    if n not in ini:ini[n]=clean(g.ini(n))
    return ini[n]
def add(n,b):
    ini[n]=load(n).rstrip()+'\n\n'+b+'\n'
def edit(n,typ,name,func):
    t=load(n);src=block(t,typ,name)
    new=func(src)
    assert src!=new,(n,typ,name)
    assert t.count(src)==1
    ini[n]=t.replace(src,new)
def toxin():
    orig='GC_Chem_GLAInfantryTunnelDefender'
    b=block(clean(g.ini('Object/GC_Chem_GLAUnits')),'Object',orig)
    # Only the playable general's ground rockets get the dormant impact clouds.
    for tier,cloud in [('Beta','OCL_PoisonFieldUpgradedSmall'),('Gamma','OCL_PoisonFieldGammaSmall')]:
        weapon='GC_Chem_TunnelDefenderRocketWeapon'+tier
        name='NF_ToxinRPG'+tier
        gun=block(load('Weapon'),'Weapon',weapon)
        gun,n=re.subn(r'(?m)^;[ \t]*(ProjectileDetonationOCL\s*=\s*'+cloud+r'\b)',r'  \1',gun)
        assert n==1
        add('Weapon',gun.replace(weapon,name,1))
        b,n=re.subn(r'\b'+weapon+r'\b',name,b)
        assert n==1
    edit('Object/ChemicalGeneral','Object',orig[3:],lambda old:b.replace(orig,orig[3:],1))
    btn='GC_Chem_Command_ConstructGLAInfantryRPGTrooper'
    button=block(load('CommandButton'),'CommandButton',btn)
    edit('CommandButton','CommandButton',btn[3:],lambda old:button.replace(btn,btn[3:]).replace(orig,orig[3:]))
def enable():
    wnd='Window/Menus/ChallengeMenu.wnd'
    menu=g.read(wnd)
    assert menu.count(b'641 176')==menu.count(b'668 203')==1
    items[wnd]=menu.replace(b'641 176',b'647 154').replace(b'668 203',b'674 181')
    t=load('ChallengeMode')
    p=t.index('  GeneralPersona9');q=t.index('  GeneralPersona10',p)
    persona=t[p:q].replace('StartsEnabled = no','StartsEnabled = yes').replace('SelectionSound = none','SelectionSound = Taunts_ChinaBoss104').replace('Campaign = unimplemented','Campaign = CHALLENGE_9')
    assert 'CHALLENGE_9' in persona and 'StartsEnabled = yes' in persona
    ini['ChallengeMode']=t[:p]+persona+t[q:]
    edit('PlayerTemplate','PlayerTemplate','FactionBossGeneral',lambda s:s.replace('\nEnd','\n  GeneralImage = PNBossGen_S\n  MedallionRegular = ChinaGeneral_slvr\n  MedallionHilite = ChinaGeneral_blue\n  MedallionSelect = ChinaGeneral_orng\nEnd'))
    ini['Campaign'],order=routes(load('Campaign'))
    Path('qa/routes.json').write_text(json.dumps(order,indent=2))

def kassad():
    ea=clean(g.ini('Object/GC_Slth_GLAUnits'))
    original='GC_Slth_GLAInfantrySniper'
    obj=block(ea,'Object',original).replace(original,'NF_KassadPathfinder',1)
    obj=obj.replace('Object = GC_Slth_GLABarracks','Object = Slth_GLABarracks').replace('Object = GC_Slth_GLAPalace','Object = Slth_GLAPalace\n    Object = Slth_GLABlackMarket')
    assert 'Object = Slth_GLABlackMarket' in obj
    obj=re.sub(r'(?m)^(\s*DisplayName\s*=).*$',r'\1 OBJECT:NFPathfinder',obj)
    add('Object/StealthGeneral',obj)
    button=block(load('CommandButton'),'CommandButton','GC_Slth_Command_ConstructGLAInfantrySniper')
    button=button.replace('GC_Slth_Command_ConstructGLAInfantrySniper','NF_TrainPathfinder').replace(original,'NF_KassadPathfinder').replace('CONTROLBAR:ConstructGLAInfantrySniper','CONTROLBAR:NFPathfinder').replace('CONTROLBAR:ToolTipGLABuildSniper','CONTROLBAR:NFPathfinderTip')
    add('CommandButton',button)
    edit('CommandSet','CommandSet','Slth_GLABarracksCommandSet',lambda b:b.replace('  11 =','  8  = NF_TrainPathfinder\n  11 ='))
    def append(o,m):return o[:o.rindex('\nEnd')]+'\n'+m+'\nEnd'
    radar=block(ea,'Object','GC_Slth_GLAVehicleRadarVan')
    stealth=re.search(r'(?ms)^  Behavior = StealthUpdate.*?^  End\b',radar)[0].replace('ModuleTag_20','NF_RadarVeil')
    edit('Object/StealthGeneral','Object','Slth_GLAVehicleRadarVan',lambda b:append(b,stealth))
    gun=block(load('Weapon'),'Weapon','GC_Slth_GLAJarmenKellRifle').replace('GC_Slth_GLAJarmenKellRifle','NF_ClearWindow',1)
    gun=re.sub(r'(?m)^\s*ClipSize\s*=.*$','  ClipSize = 1',gun)
    gun=re.sub(r'(?m)^\s*ClipReloadTime\s*=.*$','  ClipReloadTime = 30000\n  AutoReloadsClip = Yes',gun)
    assert 'AllowAttackGarrisonedBldgs' in gun and '30000' in gun
    add('Weapon',gun)
    def kell(o):
        o=re.sub(r'(?m)^([ \t]*Weapon\s*=\s*SECONDARY GLAJarmenKellVehiclePilotSniperRifle)',r'    Weapon = TERTIARY NF_ClearWindow\n\1',o)
        return o
    edit('Object/StealthGeneral','Object','Slth_GLAInfantryJarmenKell',kell)
def build():
    for name in ('qa','output'):Path(name).mkdir(exist_ok=True)
    toxin();enable();technology(edit,load,add);kassad()
    for btn,key in [('Slth_Command_ConstructGLAInfantryJarmenKell','NFKell'),('Slth_Command_ConstructGLAVehicleRadarVan','NFRadar'),('Chem_Command_ConstructGLAInfantryRPGTrooper','NFRPG')]:
        edit('CommandButton','CommandButton',btn,lambda b:re.sub(r'CONTROLBAR:ToolTipGLABuild\w+', 'CONTROLBAR:'+key,b))
    for k,t in ini.items():
        if t!=clean(g.ini(k)):items['Data/INI/'+k+'.ini']=t.replace('\n','\r\n').encode('latin1')
    localize(g,items)
    compile_maps(g,items)
    Path('qa/inputs.json').write_text(json.dumps(g.inputs,indent=2,sort_keys=True))
    dst=Path('output/NineFronts.big')
    tmp=dst.with_suffix('.building')
    bigwrite(tmp,items)
    check=Big(tmp)
    for path,b in items.items():
        assert check.read(path)==b
        assert not re.search(rb'ChinaTankT98|NVT98|T98Original|BuildT98|TipT98|T98Tank',b,re.I),path
    assert not any(k.lower().endswith(('.dds','.tga','.w3d','.wav','.bik','.exe','.dll')) for k in items)
    tmp.replace(dst)
    manifest={k:sha(v) for k,v in items.items()}
    Path('qa/manifest.json').write_text(json.dumps(manifest,indent=2))
    print(len(items),'files,',dst.stat().st_size,'bytes SHA256',sha(dst.read_bytes()))
if __name__=='__main__':build()

