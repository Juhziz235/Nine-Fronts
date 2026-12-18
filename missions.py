"""Export two optional standalone single-player missions for World Builder."""
from pathlib import Path
if __name__=='__main__':
    import os
    from install import locate
    os.environ['NF_GAME']=str(locate())
from encounters import build_world
from zh import Game,sha
from ck import Ck

def export(game,out):
    for infantry,slug in [(True,'Nine Fronts - Fai at the Crossings'),(False,'Nine Fronts - Juhziz in the Minefield')]:
        w=build_world(game,infantry)
        # The retail custom mission menu has no Challenge roster or automatic starting army.
        w.sides[2].update(playerFaction='FactionAmericaSuperWeaponGeneral',playerColor=0xff4275de)
        x,y=w.waypoints['Player_1_Start']
        a,b=(375,1405) if infantry else (345,1285)
        w.unit('SupW_AmericaCommandCenter',x,y,-1.5708,owner='teamThePlayer',uid='AlexHQ')
        w.unit('SupW_AmericaVehicleDozer',a,b,0.0,owner='teamThePlayer',uid='AlexDozer')
        raw=w.serialize()
        m=Ck(raw)
        assert m.sides[2]['playerIsHuman'] and m.sides[2]['playerFaction']=='FactionAmericaSuperWeaponGeneral'
        assert sorted(n for n,d,*_ in m.obj if d.get('originalOwner')=='teamThePlayer')==['SupW_AmericaCommandCenter','SupW_AmericaVehicleDozer']
        folder=Path(out)/slug
        folder.mkdir(parents=True,exist_ok=True)
        dest=folder/(slug+'.map')
        dest.write_bytes(raw)
        print(slug,len(raw),len(m.sch),sha(dest.read_bytes()))
if __name__=='__main__':
    export(Game(Path(os.environ['NF_GAME'])),'missions')

