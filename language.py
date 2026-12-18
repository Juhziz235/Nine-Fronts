"""Merge our additions into the owner's local string table. No other mod or translated CSF required."""
from csf import Csf
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent/'locales'
UI={}
for line in (ROOT/'interface.tsv').read_text(encoding='utf-8').splitlines():
    code,*values=line.split('|')
    assert code not in UI and len(values)==17 and all(values)
    UI[code]=values
assert len(UI)==9
LANGS={'chinese':'tchinese','chinesetraditional':'tchinese','traditionalchinese':'tchinese','korean':'koreana',
       'portuguese':'brazilian','portuguesebrazil':'brazilian','brazilianportuguese':'brazilian','brazil':'brazilian','ptbr':'brazilian',
       'polski':'polish','spanishspain':'spanish','german2':'german'}
def language(name):
    key=re.sub('[^a-z]','',name.lower())
    return LANGS.get(key,key)

def overlay(raw,code):
    c=Csf(raw)
    label,unknown,style,bio,campaign,upgrade,tip,sniper,sntip,kell,van,toxin,custom,start,win,lose,atc=UI[code]
    for k,v in {
        'INI:FactionBossGeneral':label,'SIDE:Boss':label,'GUI:BioDOBEntry_Pos9':unknown,
        'GUI:BioStrategyEntry_Pos9':style,'TOOLTIP:BioStrategyLong_Pos9':bio,
        'CAMPAIGN:CHALLENGE_9':'[NF] '+campaign,
        'UPGRADE:ChemToxinRockets':upgrade,'CONTROLBAR:ChemToxinRockets':upgrade,
        'CONTROLBAR:TipChemToxinRockets':tip,'OBJECT:NFPathfinder':sniper,'CONTROLBAR:NFPathfinder':sniper,
        'CONTROLBAR:NFPathfinderTip':sntip}.items():c.set(k,v)
    for key,t in [('GUI:CustomMission',custom),('GUI:StartCustomMission',start)]:
        if not c.labels.get(key.lower()):c.set(key,t)
    for i in range(9):
        name=f'CAMPAIGN:CHALLENGE_{i}'
        c.set(name,'[NF] '+c.labels[name.lower()])
    for key,source,text in [('NFKell','JarmenKell',kell),('NFRadar','RadarVan',van),('NFRPG','RPGTrooper',toxin)]:
        base=c.labels.get('controlbar:tooltipglabuild'+source.lower(),'').strip()
        c.set('CONTROLBAR:'+key,(base+'\n\n'+text).strip())
    # Some EA language packs contain an untranslated internal English transcript under BossChi.
    # Other languages use new, independently prepared subtitles. Only English takes its source from the CSF.
    if code=='english':
        lines=[c.labels[f'dialogevent:taunts_bosschi{n:03}subtitle'].strip().lstrip('*').replace('\x85','...') for n in range(1,113)]
        for a,b in [('No I will','Now I will'),('your wraith','your wrath'),('my wraith','my wrath'),
                    ('You forces','Your forces'),('Scud Strom','Scud Storm'),('you planes','your planes'),
                    ('you people','your people'),('shall mediate','shall meditate'),('a fools tactic',"a fool's tactic"),
                    ('a moments pause',"a moment's pause")]:
            lines=[line.replace(a,b) for line in lines]
    else:
        lines=(ROOT/(code+'.txt')).read_text(encoding='utf-8').strip().splitlines()
    assert len(lines)==112 and all(line.strip() for line in lines)
    for n,text in enumerate(lines,1):
        c.set(f'DialogEvent:Taunts_ChinaBoss{n:03}Subtitle','\n'+text)
    # On a player victory the opponent says its Defeated remark. Keep translated entries if present.
    for pos,actor,first in [(7,'Infantry',95),(8,'Demo',93),(9,'ChinaBoss',108)]:
        for n,(outcome,fallback) in enumerate([('Defeated',win),('Victorious',lose)],first):
            key=f'GUI:Bio{outcome}Entry_Pos{pos}'
            if c.labels.get(key.lower(),'').strip().upper() in ('','TBD','TBA'):
                speech=f'dialogevent:taunts_{actor}{n:03}subtitle'.lower()
                remark=lines[n-1] if pos==9 else c.labels.get(speech,'').strip().lstrip('*')
                c.set(key,fallback if remark.upper() in ('','TBD','TBA') else remark)
    laugh={'tchinese':'哈哈哈哈！','koreana':'하하하하!','spanish':'¡Ja, ja, ja!','brazilian':'Ha, ha, ha!'}.get(code,'Ha ha ha!')
    extra={'GCAnnouncer25':win,'GCAnnouncer27':lose,'AirTrafficControl01':atc,'Demo100':'!','Demo101':'… '+laugh}
    for general,first,last in [('Demo',98,99),('Infantry',99,102),('Stealth',105,106),('Nuke',98,101),('Turtle',105,105)]:
        for i in range(first,last+1):extra[general+str(i).zfill(3)]=laugh
    for k,t in extra.items():
        key='DialogEvent:Taunts_'+k+'Subtitle'
        if not c.labels.get(key.lower()):c.set(key,'\n'+t)
    result=c.dump()
    final=Csf(result)
    assert final.dump()==result
    assert all(final.labels[k]==v for k,(_,v) in c.edits.items())
    assert all(final.labels[k]==v for k,v in c.labels.items() if k not in c.edits)
    return result

def localize(game,items):
    paths=game.find(r'^data\\[^\\]+\\generals\.csf$')
    if not paths:raise FileNotFoundError('Generals.csf missing. Verify the installed Zero Hour language in Steam.')
    for path in paths:
        raw=game.read(path)
        code=language(path.split('\\')[1])
        if code not in UI:raise ValueError('Unsupported Zero Hour language folder '+path)
        name=game.d[path].files[path][0].replace('\\','/')
        items[name]=overlay(raw,code)
        print('Language:',code,name)

