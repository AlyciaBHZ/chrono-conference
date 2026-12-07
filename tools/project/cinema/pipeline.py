#!/usr/bin/env python3
"""Reproduce the keynote cinema stages from the conference checkout."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.request import Request, urlopen
import zipfile

from common import BOOKS, HERE, LIVE, METAVERSE, REPO, TILES, WORK, archive_media, chrome_path, font_path, media, read_json

SITE_BASE = 'http://127.0.0.1:8000/chrono-conference'
NETWORK = (LIVE, BOOKS, TILES)
DEPS = ('numpy','PIL','cv2','skia','soundfile')
STEMS_URL = 'https://github.com/ChronoAIProject/chrono-conference/releases/download/'
RELEASE_TAG = 'v0.5.0-rc.1'
LIVE_SHOTS = ('site','arena','portal','ops','v1','v2','v3','v4','obs','observatory','books')


def doctor(args, env):
    def browser():
        subprocess.run(['node',HERE/'browser.mjs','--probe'],cwd=REPO,env=env,check=True,timeout=90)

    def tool(name):
        flag = '-version' if name in ('ffmpeg','ffprobe') else '--version'
        done = subprocess.run([name,flag],capture_output=True,text=True,check=True,timeout=15)
        return done.stdout.splitlines()[0]

    def reach(url):
        with urlopen(Request(url,headers={'User-Agent':'cinema-pipeline/1'}),timeout=15) as handle:
            return f'HTTP {handle.status}'

    def dependency(name):
        if importlib.util.find_spec(name) is None:
            raise ImportError(f'{name} is missing')
        imported = __import__(name)
        return getattr(imported,'__version__', 'installed')

    checks = [(name,lambda n=name: tool(n)) for name in ('git','ffmpeg','ffprobe','node','npm')]
    checks.append(('Chrome or Playwright with WebGL 2',browser))
    checks.extend((name,lambda n=name: dependency(n)) for name in DEPS)
    checks.extend((f'font {role}',lambda r=role: font_path(r)) for role in ('zh','mono','head','sans','thin'))
    checks.extend((url,lambda u=url: reach(u)) for url in (*NETWORK,METAVERSE.removesuffix('.git')))
    failed = []
    for label,probe in checks:
        if args.dry_run:
            print('would check',label)
            continue
        try:
            detail = probe()
            print('ok',label,detail or '',flush=True)
        except (OSError,ImportError,subprocess.SubprocessError,ValueError) as error:
            print('failed',label,error,file=sys.stderr)
            failed.append(label)
    return int(bool(failed))


def run_script(rel, env, *argv):
    path = HERE/rel
    command = 'node' if path.suffix=='.mjs' else sys.executable
    subprocess.run([command,path,*map(str,argv)],cwd=REPO,env=env,check=True)


def unpack_seed(archive, work, expected=None):
    if isinstance(archive,Path):
        cached = archive
    else:
        cached = work/'release-seed.download'
        with urlopen(Request(archive,headers={'User-Agent':'cinema-pipeline/1'}),timeout=90) as handle, tempfile.NamedTemporaryFile(dir=work,delete=False) as tmp:
            part = Path(tmp.name)
            try:
                shutil.copyfileobj(handle,tmp)
                tmp.close()
                part.replace(cached)
            finally:
                part.unlink(missing_ok=True)
    with cached.open('rb') as handle:
        digest = hashlib.file_digest(handle,'sha256').hexdigest()
    if expected and digest!=expected.lower():
        raise ValueError(f'Seed SHA-256 mismatch: {digest}')
    folder = work/('seed-'+digest)
    if folder.is_dir():
        return folder
    with tempfile.TemporaryDirectory(dir=work) as temp:
        staging = Path(temp)/'seed'
        staging.mkdir()
        if zipfile.is_zipfile(cached):
            with zipfile.ZipFile(cached) as bundle:
                for member in bundle.infolist():
                    target = (staging/member.filename).resolve()
                    if not target.is_relative_to(staging):
                        raise ValueError(f'Archive entry escapes the seed directory: {member.filename}')
                bundle.extractall(staging)
        else:
            with tarfile.open(cached) as bundle:
                bundle.extractall(staging,filter='data')
        contents = list(staging.iterdir())
        root = contents[0] if len(contents)==1 and contents[0].is_dir() else staging
        root.rename(folder)
    return folder


def configure(args):
    work = args.work_dir.expanduser().resolve()
    if work.is_relative_to(REPO) and not work.is_relative_to(REPO/'.cache'):
        raise ValueError('Use a work directory outside the checkout or under its .cache directory')
    env = {
        **os.environ, 'PYTHONPATH':os.pathsep.join(map(str,(HERE,HERE/'decks'))),
        'CINEMA_WORK':str(work),
        'CINEMA_LIVE_STATS':str(getattr(args,'live_stats',None) or work/'live-stats.json'),
    }
    if getattr(args,'metrics',None):
        env['CINEMA_METRICS'] = str(args.metrics.resolve())
    if args.command in ('doctor','camera','capture-live') and not getattr(args,'dry_run',False):
        path = chrome_path()
        if path:
            env['CHROME_BIN'] = str(path)
    seed = getattr(args,'stems_dir',None) or Path(os.environ.get('CINEMA_SEED',work/'seed'))
    if archive := getattr(args,'seed_archive',None):
        work.mkdir(parents=True,exist_ok=True)
        seed = unpack_seed(archive,work,args.seed_sha256)
    else:
        if getattr(args,'seed_sha256',None):
            raise ValueError('--seed-sha256 needs --seed-archive')
    env['CINEMA_SEED'] = str(seed.expanduser().resolve())
    return work, env


def capture_live(args, env):
    env['CINEMA_SITE_BASE'] = args.site_base
    env['CINEMA_GPU'] = args.gpu
    if args.blocklist:
        env['CINEMA_BLOCKLIST'] = str(args.blocklist.resolve())
    run_script('production/capture.mjs',env,*(args.shot or ()))
    grading = {'site':1,'arena':2,'portal':3,'ops':4,'obs':6}
    takes = [number for key,number in grading.items() if not args.shot or key in args.shot]
    if takes:
        run_script('production/conform.py',env,*takes)


def camera(args, work, env):
    from camera.earth import NAMES, prepare
    from venue import build_metaverse, viewer
    shadow = work/'metaverse'
    if not args.viewer_url:
        sdk, web, scene = build_metaverse(shadow,args.metaverse_ref,env)
        context = viewer(sdk,web,scene,env,args.share_url,args.scene_seq)
    else:
        from contextlib import nullcontext
        context = nullcontext(args.viewer_url)
    earth = (args.earth_dir or work/'earth').expanduser().resolve()
    if args.earth_dir:
        for name in NAMES:
            require(earth/name)
    else:
        prepare(earth)
    three = (args.three_dir or shadow/'web/node_modules/three/build').resolve()
    require(three/'three.module.js')
    env.update(CINEMA_EARTH=str(earth),CINEMA_THREE=str(three),CINEMA_GPU=args.gpu)
    for take in args.ids:
        number = [0,2,3,1,5,4,0,6,1,4,4][int(take)]
        media(work/'decks',f'v11_deck{number:02d}_*_screen16x9')
    if any(take in ('0','1','2','6') for take in args.ids) or args.deep_lobby:
        require(work/'live-ui/o1_stations_radar_cabin_galaxies.mp4')
    if args.deep_lobby:
        media(work/'deep-assets/m03','m03_ui01_')
        media(work/'deep-assets/m04','m04_ui02_')
    params = 'ids='+','.join(args.ids)+('&scout' if args.scout else '')
    if args.deep_lobby:
        params += '&deep-lobby'
    with context as address:
        env['CINEMA_VIEWER'] = address
        run_script('camera/session.mjs',env,params)
    if not args.scout:
        run_script('camera/verify.py',env,*args.ids)
        if set('01234567').issubset(args.ids):
            run_script('camera/contact.py',env)


def require(path):
    if not path.is_file():
        raise FileNotFoundError(f'Missing input {path}')
    return path


def frozen(work, output=None):
    edit = work/'edit'
    tag = RELEASE_TAG
    base = 'launch-keynote_'
    output = output or work/('frozen-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    if output.exists():
        raise FileExistsError(f'Frozen target already exists: {output}')
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staging = Path(temp)/'media'
        staging.mkdir()
        sources = {
            base+'virtual-launch-2026_narrated_EN_subs_ZH-EN.mp4':edit/'feature'/f'{base}feature-2026_1080p.mp4',
            base+'virtual-launch-2026_720p_narrated.mp4':edit/'feature'/f'{base}feature-2026_720p.mp4',
            base+'virtual-launch-2026_cover.jpg':edit/'cover/v11_cover_master.jpg',
            base+'viral-teaser-2026_cover.jpg':edit/'cover/trailer-cover.jpg',
            base+tag+'_chapters.vtt':edit/'feature/chapters.vtt',
            'chapters.vtt':edit/'feature/chapters.vtt',
        }
        for size in ('1080p','720p'):
            filename = base+f'viral-teaser-2026_{size}.mp4'
            sources[filename] = edit/'trailer'/filename
        for mid in range(1,11):
            for ext in ('mp4','jpg'):
                filename = f'M{mid:02d}.{ext}'
                sources[base+tag+'_'+filename] = edit/'modules'/filename
        for name,source in sources.items():
            shutil.copy2(require(source),staging/name)
        feature = read_json(edit/'feature/feature-manifest.json')
        for row in feature['modules']:
            row['file'] = base+tag+'_'+row['id']+'.mp4'
            row['thumbnail'] = base+tag+'_'+row['id']+'.jpg'
        for label in ('1080p','720p'):
            entry = feature['feature'][label]
            entry['file'] = next(name for name,src in sources.items() if src.name==entry['file'])
        (staging/'feature-manifest.json').write_text(json.dumps(feature,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        shutil.copy2(edit/'trailer/trailer-manifest.json',staging/'trailer-manifest.json')
        sums = []
        for path in sorted(staging.iterdir()):
            with path.open('rb') as handle:
                sums.append(f"{hashlib.file_digest(handle,'sha256').hexdigest()}  {path.name}")
        (staging/'SHA256SUMS').write_text('\n'.join(sums)+'\n',encoding='utf-8')
        staging.rename(output)
    return output


def edit(args, work, env):
    seed = Path(env['CINEMA_SEED'])
    for filename in ('books/M09_mix.wav','trailer/teaser-premix.wav'):
        require(seed/filename)
    for i in range(1,10):
        require(seed/'audio/modules'/f'M{i:02d}_mix.wav')
    for key in ('c02','ui05'):
        archive_media(key,seed)
    require(Path(env['CINEMA_LIVE_STATS']))
    if args.patched_audio:
        folder = args.patched_audio.resolve()
        env['CINEMA_BOOKS_MIX'] = str(require(folder/'M09-patched.wav'))
        env['CINEMA_TRAILER_MIX'] = str(require(folder/'trailer-patched.wav'))
        if (folder/'M07-patched.wav').is_file():
            env['CINEMA_OBSERVATORY_MIX'] = str(folder/'M07-patched.wav')
        env['CINEMA_AUDIO_RECEIPT'] = str(require(folder/'audio-receipt.json'))
    output = args.output_dir.resolve() if args.output_dir else None
    if output and (output.exists() or not output.name.startswith('frozen-')):
        raise ValueError(f'--output-dir must name a new frozen-* directory: {output}')
    env['CINEMA_JOBS'] = str(args.jobs)
    for stage in ('edit','m09_edit','build_feature','build_trailer','visuals','covers'):
        run_script(f'edit/{stage}.py',env)
    files = sorted((work/'edit/feature').glob('launch-keynote_feature-*.mp4'))
    run_script('edit/captions.py',env,*files)
    print('Frozen media:',frozen(work,output))


def mount_local(args):
    source = args.frozen_dir.resolve()
    if not source.is_dir() or not source.name.startswith('frozen-'):
        raise ValueError('mount-local needs a built frozen-* directory')
    dest = REPO.resolve()/'_site/cinema'
    original = (REPO/'static/cinema/index.html').read_text(encoding='utf-8')
    editions = ((RELEASE_TAG,'media',source),('v0.4.0-rc.2','media-rc2',args.rc2_dir),
                ('v0.3.0-rc.1','media-v03',args.v03_dir))
    manifest = source/'feature-manifest.json'
    clock = {row['id']:row for row in read_json(manifest)['modules']} if manifest.is_file() else None
    primary_files = {f'launch-keynote_{RELEASE_TAG}_chapters.vtt':'chapters.vtt'}
    for module_id, row in (clock or {}).items():
        for suffix, field in (('mp4','file'),('jpg','thumbnail')):
            name = f'launch-keynote_{RELEASE_TAG}_{module_id}.{suffix}'
            primary_files[name] = Path(row.get(field,name)).name
    archives = {
        'launch-keynote_virtual-launch-2026_narrated_EN_subs_ZH-EN.mp4':'feature/launch-keynote_feature-2026_1080p.mp4',
        'launch-keynote_virtual-launch-2026_720p_narrated.mp4':'feature/launch-keynote_feature-2026_720p.mp4',
        'launch-keynote_virtual-launch-2026_cover.jpg':'feature/cover-taiji.jpg',
        'launch-keynote_viral-teaser-2026_1080p.mp4':'trailer/launch-keynote_viral-teaser-2026_1080p.mp4',
        'launch-keynote_viral-teaser-2026_720p.mp4':'trailer/launch-keynote_viral-teaser-2026_720p.mp4',
        'launch-keynote_viral-teaser-2026_cover.jpg':'trailer/trailer-poster.jpg',
    }
    links = {}
    for tag, target, root in editions:
        if root is None:
            continue
        if not root.is_dir():
            raise ValueError(f'Mount source is not a directory: {root}')
        prefix = STEMS_URL+tag+'/'
        for name in set(re.findall(re.escape(prefix)+r'([\w.-]+)',original)):
            path = root/name
            if not path.is_file():
                if target=='media':
                    path = root/primary_files.get(name,name)
                elif target=='media-rc2':
                    path = root/archives[name]
            links[dest/target/name] = require(path).resolve()
        original = original.replace(prefix,f'./{target}/')
    for link in links:
        if not link.parent.is_symlink() and link.exists() and not link.is_symlink():
            raise FileExistsError(f'Existing file at {link}')
    dest.mkdir(parents=True,exist_ok=True)
    for directory in {link.parent for link in links}:
        if directory.is_symlink():
            directory.unlink()
        directory.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        for link,path in links.items():
            pending = Path(temp)/link.name
            pending.symlink_to(os.path.relpath(path,link.parent))
            pending.replace(link)
    if clock is not None:
        match = re.search(r'const modules = (\[.*?\]);',original,re.S)
        if match is None:
            raise ValueError('Screening room has no module catalog')
        modules = json.loads(match[1])
        for module in modules:
            row = clock[module['id']]
            module.update(start_s=row['start_frame']/30,end_s=row['end_frame_exclusive']/30,
                          duration_frames=row['frame_count'])
        original = original[:match.start(1)]+json.dumps(modules,ensure_ascii=False,indent=2)+original[match.end(1):]
    temporary = dest/'index.pending.html'
    temporary.write_text(original,encoding='utf-8')
    temporary.replace(dest/'index.html')
    print(dest/'index.html')


def archive_path(value):
    if value.startswith('https://'):
        return value
    return Path(value).expanduser().resolve()


def parser():
    app = argparse.ArgumentParser(description=__doc__)
    sub = app.add_subparsers(dest='command',required=True)
    parser_common = argparse.ArgumentParser(add_help=False)
    parser_common.add_argument('--work-dir',type=Path,default=WORK)
    seed = argparse.ArgumentParser(parents=[parser_common],add_help=False)
    choice = seed.add_mutually_exclusive_group()
    choice.add_argument('--stems-dir',type=Path)
    choice.add_argument('--seed-archive',type=archive_path)
    seed.add_argument('--seed-sha256')
    metrics = argparse.ArgumentParser(add_help=False)
    metrics.add_argument('--live-stats',type=Path)
    metrics.add_argument('--metrics',type=Path,help='Dated metrics JSON overrides')
    gpu = argparse.ArgumentParser(add_help=False)
    gpu.add_argument('--gpu',choices=('auto','metal','gpu','swiftshader'),default='auto')
    doc = sub.add_parser('doctor',parents=[parser_common])
    doc.add_argument('--dry-run',action='store_true')
    sub.add_parser('deep-assets',parents=[parser_common])
    deck = sub.add_parser('decks',parents=[seed,metrics])
    deck.add_argument('--number',type=int,choices=range(7))
    cam = sub.add_parser('camera',parents=[parser_common,gpu])
    cam.add_argument('--metaverse-ref',default='dev')
    cam.add_argument('--share-url',default=os.environ.get('CINEMA_METAVERSE_SHARE_URL'))
    cam.add_argument('--scene-seq',type=int)
    cam.add_argument('--viewer-url',type=str)
    cam.add_argument('--three-dir',type=Path)
    cam.add_argument('--earth-dir',type=Path)
    takes = [str(index) for index in range(11)]
    cam.add_argument('--ids',nargs='+',choices=takes,default=takes)
    cam.add_argument('--scout',action='store_true')
    cam.add_argument('--deep-lobby',action='store_true',help='Also shoot the two v12 chapter-specific lobby plates')
    live = sub.add_parser('capture-live',parents=[parser_common,gpu])
    live.add_argument('--site-base',default=SITE_BASE)
    live.add_argument('--blocklist',type=Path)
    live.add_argument('--shot',action='append',choices=LIVE_SHOTS)
    sound = sub.add_parser('sound-patch',parents=[seed,metrics])
    for name in ('books-voice','trailer-voice','voice-model','books-text','trailer-text','feature-pcm',
                 'model-dir','voice-dir','feature-score'):
        sound.add_argument('--'+name,type=Path)
    sound.add_argument('--voice-command')
    cutting = sub.add_parser('edit',parents=[seed,metrics])
    cutting.add_argument('--patched-audio',type=Path)
    cutting.add_argument('--output-dir',type=Path)
    cutting.add_argument('--jobs',type=int,choices=range(1,6),default=2)
    mount = sub.add_parser('mount-local')
    mount.add_argument('frozen_dir',type=Path)
    mount.add_argument('--rc2-dir',type=Path)
    mount.add_argument('--v03-dir',type=Path)
    return app


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command=='mount-local':
            mount_local(args)
            return 0
        work, env = configure(args)
        if args.command=='doctor':
            return doctor(args,env)
        if args.command=='deep-assets':
            run_script('deep_assets/render.py',env)
        elif args.command=='decks':
            if args.number is None:
                run_script('decks/decks.py',env)
            else:
                for height in (818,1080):
                    run_script('decks/decks.py',env,args.number,height)
        elif args.command=='capture-live':
            capture_live(args,env)
        elif args.command=='camera':
            camera(args,work,env)
        elif args.command=='sound-patch':
            from sound import patch
            os.environ.update({key:value for key,value in env.items() if key in ('CINEMA_METRICS','CINEMA_LIVE_STATS')})
            patch(args,Path(env['CINEMA_SEED']),work/'sound-patch')
        else:
            edit(args,work,env)
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:
        print('cinema:',error,file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())
