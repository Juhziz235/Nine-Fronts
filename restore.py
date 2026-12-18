import re
from zh import block
def technology(edit,load,add):
    def slot(cs,pos,button):
        def place(b):
            assert not re.search(r'(?m)^[ \t]*'+str(pos)+r'[ \t]*=',b),(cs,pos)
            disabled=r'(?im)^;[ \t]*'+str(pos)+r'[ \t]*=[ \t]*'+re.escape(button)+r'[ \t]*$'
            line=f'  {pos} = {button}'
            if re.search(disabled,b):return re.sub(disabled,line,b)
            return re.sub(r'(?im)^End\b',line+'\nEnd',b)
        edit('CommandSet','CommandSet',cs,place)
    def attach(b,extra):
        return re.sub(r'(?im)^End\b',extra+'\nEnd',b)
    def object_(ini,obj,transform):edit('Object/'+ini,'Object',obj,transform)
    def cameo(b,num,name):
        return re.sub(r'(?m)^(Object [^\n]+\n)',r'\1'+f'  UpgradeCameo{num} = {name}\n',b)
    # Superweapon general. A stock EMP Patriot already owns the drone production module.
    slot('SupW_AmericaPatriotBatteryCommandSet',1,'SupW_Command_ConstructAmericaVehiclePointDefenseDrone')
    object_('SuperWeaponGeneral','SupW_AmericaPatriotBattery',lambda b:cameo(b,1,'SupW_Upgrade_AmericaPointDefenseDrone'))
    object_('SuperWeaponGeneral','SupW_AmericaVehiclePointDefenseDrone',lambda b:re.sub(r'(?m)^([ \t]*UpgradeToRemove\s*=\s*)Upgrade_AmericaBattleDrone[^\n]*',r'\1SupW_Upgrade_AmericaPointDefenseDrone',b))
    # The general-specific challenge Quad Cannon supplies the extra weapon sets for all salvage states.
    slot('Slth_GLABlackMarketCommandSet',9,'GC_Slth_Command_UpgradeGLAQuadCannonSnipeGun')
    def quad(b):
        src=block(load('Object/GC_Slth_GLAUnits'),'Object','GC_Slth_GLAVehicleQuadCannon')
        opt=re.findall(r'(?ms)^  WeaponSet[ \t]*\n.*?^  End\b',src)
        opt=[part for part in opt if 'GC_Slth_QuadCannonSnipeGun' in part]
        assert len(opt)==3
        b=cameo(b,3,'GC_Slth_Upgrade_GLAQuadCannonSnipe')
        b=b.replace('  ArmorSet','\n'.join(opt)+'\n  ArmorSet',1)
        b=b.replace('ControlledWeaponSlots = PRIMARY SECONDARY','ControlledWeaponSlots = PRIMARY SECONDARY TERTIARY')
        b=re.sub(r'(?m)^([ \t]*Weapon(?:FireFXBone|RecoilBone|MuzzleFlash)[ \t]*=[ \t]*)SECONDARY([ \t]+Barrel\w*[^\n]*)$',r'\g<0>\n\1TERTIARY\2',b)
        return attach(b,'  Behavior = WeaponSetUpgrade ModuleTag_SniperAmmo\n    TriggeredBy = GC_Slth_Upgrade_GLAQuadCannonSnipe\n  End')
    object_('StealthGeneral','Slth_GLAVehicleQuadCannon',quad)
    # Two original palace command sets (before and after the demolition research).
    for suffix in ('','Upgrade'):
        slot('Demo_GLAPalaceCommandSet'+suffix,12,'Demo_Command_UpgradeGLADemoTrapHighExplosiveBomb')
    object_('DemoGeneral','Demo_GLADemoTrap',lambda b:attach(cameo(b,1,'Demo_Upgrade_GLADemoTrapHighExplosiveBomb'),
      '  Behavior = WeaponBonusUpgrade ModuleTag_HighExplosive\n    TriggeredBy = Demo_Upgrade_GLADemoTrapHighExplosiveBomb\n  End'))
    edit('Weapon','Weapon','Demo_DemoTrapDetonationWeapon',lambda b:attach(b,'  WeaponBonus = PLAYER_UPGRADE DAMAGE 200%'))
    # The stock missile already selects normal, beta and gamma toxin effects using this player upgrade.
    edit('Upgrade','Upgrade','RocketBuggyToxinUpgrade',lambda b:attach(b,'  DisplayName = UPGRADE:ChemToxinRockets\n  ButtonImage = SUAnthraxGamma'))
    add('CommandButton','''CommandButton Chem_Command_UpgradeBuggyToxin
  Command = PLAYER_UPGRADE
  Upgrade = RocketBuggyToxinUpgrade
  TextLabel = CONTROLBAR:ChemToxinRockets
  ButtonImage = SUAnthraxGamma
  ButtonBorderType = UPGRADE
  DescriptLabel = CONTROLBAR:TipChemToxinRockets
End''')
    slot('Chem_GLABlackMarketCommandSet',7,'Chem_Command_UpgradeBuggyToxin')
    object_('ChemicalGeneral','Chem_GLAVehicleRocketBuggy',lambda b:cameo(b,4,'RocketBuggyToxinUpgrade'))
    # Both distinct Nuke projectiles have their own WeaponBonusUpgrade. Fusion speed stays stock.
    for suffix in ('','Upgrade'):
        slot('Nuke_ChinaNuclearMissileCommandSet'+suffix,7,'Nuke_Command_UpgradeChinaWGUraniumShells')
    for name in ('BattleMaster','Overlord'):
        object_('NukeGeneral','Nuke_ChinaTank'+name,lambda b:b.replace('= Upgrade_ChinaWGUraniumShells','= Nuke_Upgrade_ChinaWGUraniumShells'))
    # The promotions menu has only four first-row cells. Leave the actual two Rank 1 requirements unchanged.
    slot('Tank_SCIENCE_CHINA_CommandSetRank1',3,'Tank_Command_PurchaseScienceGattlingTankTraining')
    slot('Tank_SCIENCE_CHINA_CommandSetRank3',2,'Tank_Command_PurchaseScienceOverlordTraining')
    for name,tech in [('Emperor','Overlord'),('Gattling','GattlingTank')]:
        def train(b):
            return re.sub(r'(?ms)^[ \t]*Behavior\s*=\s*VeterancyGainCreate[ \t]+\w+[ \t]*\n\s*StartingLevel\s*=\s*VETERAN\s*End\b',
                r'\g<0>'+'\n  Behavior = VeterancyGainCreate ModuleVet_EliteTraining\n    StartingLevel = ELITE\n    ScienceRequired = SCIENCE_'+tech+'Training\n  End',b)
        object_('TankGeneral','Tank_ChinaTank'+name,train)
    # Reconnect the Nuke general's dormant 4-minute special using the stock China air delivery and tactical bomb.
    slot('Nuke_SCIENCE_CHINA_CommandSetRank3',2,'Nuke_Command_PurchaseScienceNukeDrop')
    for suffix in ('','Upgrade'):
        slot('Nuke_ChinaCommandCenterCommandSet'+suffix,11,'Nuke_Command_NukeDrop')
    drop=block(load('ObjectCreationList'),'ObjectCreationList','SUPERWEAPON_ClusterMines')
    drop=drop.replace('SUPERWEAPON_ClusterMines','Nuke_OCL_TacticalDrop').replace('ClusterMinesBomb 1','NukeBomb 1').replace('SCCClusterMines_China','EXTargeterAlpha')
    assert 'NukeBomb 1' in drop
    add('ObjectCreationList',drop)
    object_('NukeGeneral','Nuke_ChinaCommandCenter',lambda b:attach(b,'''  Behavior = OCLSpecialPower ModuleTag_NukeDrop
    SpecialPowerTemplate = Nuke_SuperweaponNukeDrop
    OCL = Nuke_OCL_TacticalDrop
    CreateLocation = CREATE_AT_EDGE_NEAR_SOURCE
  End'''))
