"""Local, owner-built Windows edition. Steam retail files are read only."""
import argparse,json,os,re,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FOLDER='Command & Conquer Generals - Zero Hour'

def locate(path=None):
    import winreg
    roots=[]
    if path:
        roots.append(Path(path).resolve())
    else:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k:
            steam=Path(winreg.QueryValueEx(k,'SteamPath')[0])
        libraries=steam/'steamapps/libraryfolders.vdf'
        paths=[steam]
        if libraries.is_file():
            paths.extend(Path(s.replace('\\\\','\\')) for s in re.findall(r'"path"\s+"([^"]+)"',libraries.read_text(encoding='utf-8-sig')))
        roots.extend(p/'steamapps/common'/FOLDER for p in paths)
    for game in roots:
        manifest=game.parent.parent/'appmanifest_2732960.acf'
        if manifest.is_file() and (game/'Generals.exe').is_file() and (game/'MapsZH.big').is_file() and (game/'ZH_Generals/maps.big').is_file():
            return game.resolve()
    raise SystemExit('Could not find the Steam installation. Drag its Zero Hour folder onto Build.cmd.')

def main():
    if sys.version_info<(3,9) or not __debug__:raise SystemExit('Python 3.9 or newer, with assertions enabled, is required.')
    parser=argparse.ArgumentParser()
    parser.add_argument('path',nargs='?',help='Steam Zero Hour folder')
    parser.add_argument('--play',action='store_true',help='Launch after building, rebuilding first if the client language changed')
    parser.add_argument('--import-checkpoints',action='store_true',help='Add [NF] copies of checkpoints whose stored map no longer matches the stage')
    args=parser.parse_args()
    game=locate(args.path)
    if ROOT.is_relative_to(game):raise SystemExit('Extract this kit outside the game directory and run it there.')
    os.chdir(ROOT)
    os.environ['NF_GAME']=str(game)
    from zh import Game,sha
    db=Game(game)
    pack=ROOT/'output/NineFronts.big'
    state=ROOT/'qa/local-build.json'
    fingerprint={k:sha(db.read(k)) for k in db.find(r'^data\\[^\\]+\\generals\.csf$')}
    fingerprint['appmanifest']=sha((game.parent.parent/'appmanifest_2732960.acf').read_bytes())
    previous=json.loads(state.read_text()) if state.exists() else {}
    if not args.play or not pack.is_file() or previous.get('input')!=fingerprint or previous.get('output')!=sha(pack.read_bytes()):
        import make
        make.build()
        state.write_text(json.dumps(dict(input=fingerprint,output=sha(pack.read_bytes())),indent=2))
    if args.import_checkpoints:
        import ctypes
        import saves
        docs=ctypes.create_unicode_buffer(1024)
        if ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,docs)!=0:raise SystemExit('Documents folder unavailable')
        folder=Path(docs.value)/'Command and Conquer Generals Zero Hour Data'/'Save'
        new=saves.import_checkpoints(folder,json.loads((ROOT/'qa/routes.json').read_text()))
        print('New [NF] checkpoint copies:',len(new))
    if args.play:
        subprocess.Popen([str(game/'Generals.exe'),'-mod',str(pack)],cwd=game)
    else:print('Ready. Open Play.cmd to start Nine Fronts.')
if __name__=='__main__':main()
