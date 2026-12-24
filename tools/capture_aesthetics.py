#!/usr/bin/env python3
"""Exercise the published API 2 executable using its existing screenshot mode.

Run under Xvfb on Linux, or directly on Windows. No host changes are required.
"""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe',type=Path)
    parser.add_argument('--wine')
    parser.add_argument('--only',nargs='+',help='Capture only these named cases')
    parser.add_argument('--out',type=Path,default=ROOT/'dist/captures-api2')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    profile=args.out/'profile'
    (profile/'plugins').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(args.exe,profile/'rcl.exe')
    version=json.loads((ROOT/'plugins/modern-ui/plugin.json').read_text())['version']
    shutil.copyfile(ROOT/f'dist/modern-ui-{version}.rclp',profile/'plugins/modern-ui.rclp')
    cases={
        'home':([],[],True,(1280,720)),
        'home-small':([],[],True,(800,600)),
        'settings':([1],[],True,(800,600)),
        'presets':([1,0],[],True,(1280,720)),
        'plugin-return':([2,0],[27,27,13,13],True,(1280,720)),
        'disabled':([2,0],[13,27,27],True,(1280,720)),
        'reenabled':([2,0],[13,27,27,13,13,13,27,27],True,(1280,720)),
        'practice':([],[],False,(1280,720)),
        'scoreboard':([],[],False,(1280,720)),
    }
    results=[]
    if args.only:
        unknown=set(args.only)-set(cases)
        if unknown: parser.error('unknown cases: '+', '.join(sorted(unknown)))
        previous=args.out/'captures.json'
        if previous.exists():
            results=[r for r in json.loads(previous.read_text()) if r['name'] not in args.only]
    for name,(path,keys,menu,size) in cases.items():
        if args.only and name not in args.only: continue
        (profile/'user.cfg').write_text('RCL_PLUGINS_ON modern-ui\nKEYS_IMPORTED 1\nCAMERA_IMPORTED 1\nFULLSCREEN 0\nMAX_FPS 60\n')
        events=['0.1 k32','0.14 n32'] if menu else []
        at=1.3
        def press(key):
            nonlocal at
            events.extend([f'{at:.3f} k{key}',f'{at+.025:.3f} n{key}'])
            at+=.17
        for row in path:
            for key in [40]*row+[13]: press(key)
            at+=.2
        for key in keys:
            press(key)
            at+=.2
        if name=='scoreboard': events.append('2.0 d15')
        duration=max(6 if name=='practice' else 3,at+1.2)
        bitmap=profile/f'{name}.bmp'
        command=([args.wine] if args.wine else [])+[str((profile/'rcl.exe').resolve()),'--shot',bitmap.name,str(duration),'--size',f'{size[0]}x{size[1]}']
        if menu: command.append('--menu')
        if events: command.extend(['--script',';'.join(events)])
        response=subprocess.run(command,cwd=profile,capture_output=True,timeout=120)
        (args.out/f'{name}.log').write_bytes(response.stdout+response.stderr)
        if response.returncode or not bitmap.is_file(): raise SystemExit(f'{name}: capture failed')
        Image.open(bitmap).save(args.out/f'{name}.png')
        bitmap.unlink()
        results.append({'name':name,'size':size,'script':events,'duration':duration})
        print(f'captured {name}',flush=True)
    (args.out/'captures.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__': main()
