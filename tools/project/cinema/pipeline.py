#!/usr/bin/env python3
"""Reproduce the keynote cinema stages from the conference checkout."""
import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
from fnmatch import fnmatchcase
import hashlib
from importlib import import_module, metadata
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
import tomllib
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import zipfile

from common import (ASSETS, BOOKS, HERE, LIVE, METAVERSE, REPO, SPECS, TILES, WORK,
                    archive_media, chrome_path, font_path, media, read_json, voice_python)
from redesign.prepare_m03_assets import STAGING_PNGS

SITE_BASE = 'http://127.0.0.1:8000/chrono-conference'
NETWORK = (LIVE, BOOKS, TILES)
DEPS = ('numpy','scipy','PIL','cv2','skia','soundfile')
STEMS_URL = 'https://github.com/ChronoAIProject/chrono-conference/releases/download/'
RELEASE_TAG = 'v0.5.0-rc.1'
LIVE_SHOTS = ('site','arena','portal','ops','v1','v2','v3','v4','obs','observatory','books')
TAKES = [str(index) for index in range(11)]
PIPELINE = 'tools/project/cinema/pipeline.py'
FEATURE_MASTERS = {
    '1080p': 'launch-keynote_virtual-launch-2026_narrated_EN_subs_ZH-EN.mp4',
    '720p': 'launch-keynote_virtual-launch-2026_720p_narrated.mp4',
}
TEASER_MASTERS = {size: f'launch-keynote_viral-teaser-2026_{size}.mp4' for size in FEATURE_MASTERS}
MODULE_MASTERS = {f'M{i:02d}': f'launch-keynote_{RELEASE_TAG}_M{i:02d}.mp4' for i in range(1, 11)}
ARCHIVAL_CLIP_IDS = ('c02', 'c04', 'c05', 'p1', 'ui05')


def check_voice_imports(requirements):
    for line in requirements.read_text(encoding='utf-8').splitlines():
        name, pin, _ = line.partition('#')[0].partition('==')
        if not pin:
            continue
        name = name.strip()
        dist = metadata.distribution(name)
        modules = set()
        for path in dist.files or ():
            if path.name == '__init__.py':
                parts = path.parts[:-1]
            elif len(path.parts) == 1 and path.suffix == '.py':
                parts = (path.stem,)
            else:
                continue
            if parts and all(part.isidentifier() for part in parts):
                modules.add('.'.join(parts))

        # Prefer the named module. A distribution can also live inside a namespace.
        expected = name.replace('-', '_').lower()
        module = min(modules, key=lambda m: (m.lower() != expected, m.count('.'), m), default=None)
        if module is None:
            raise ImportError(f'No importable module found for {name}')
        import_module(module)


def voice_runtime(env):
    models = REPO / '.cache/film/models'
    for pattern in ('*.onnx', '*.bin'):
        if not any(path.is_file() and path.stat().st_size for path in models.glob(pattern)):
            raise FileNotFoundError(f'Missing {pattern} in .cache/film/models. Run theme/film/setup.sh.')
    subprocess.run(
        [voice_python(), '-c',
         'from pathlib import Path; from pipeline import check_voice_imports; '
         'import sys; check_voice_imports(Path(sys.argv[1]))',
         str(REPO / 'theme/film/requirements.txt')],
        cwd=HERE, env=env, check=True, timeout=30,
    )
    return 'packages import and model files present'


def default_viewer_url():
    return read_json(SPECS/'venue.json')['viewer_url']


def doctor(args, env):
    def browser():
        subprocess.run(['node',HERE/'browser.mjs','--probe'],cwd=REPO,env=env,check=True,timeout=150)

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
    checks.append(('voice runtime',lambda: voice_runtime(env)))
    checks.extend((f'font {role}',lambda r=role: font_path(r)) for role in ('zh','mono','head','sans','thin'))
    venue_url = urlsplit(default_viewer_url())._replace(fragment='').geturl()
    checks.extend((url,lambda u=url: reach(u)) for url in (*NETWORK,METAVERSE.removesuffix('.git'),venue_url))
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


def run_script(rel, env, *argv, python=sys.executable):
    path = HERE/rel
    command = 'node' if path.suffix=='.mjs' else python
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
    # The smoke credential is mapped to the viewer variable by the caller only.
    env.pop('ONLINE_SHARE_URL', None)
    env.pop('CINEMA_VIEWER_URL', None)
    if args.command in ('doctor','camera','capture-live','build','verify-site') and not getattr(args,'dry_run',False):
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
    use_local = args.local_venue or (args.viewer_url is None and (args.share_url is not None or args.scene_seq is not None))
    if not use_local:
        context = nullcontext(args.viewer_url or default_viewer_url())
        runtime = work/'three-runtime'
        default_three = runtime/'node_modules/three/build'
        if args.three_dir is None and not (default_three/'three.module.js').is_file():
            runtime.mkdir(parents=True, exist_ok=True)
            subprocess.run(['npm', 'install', '--prefix', runtime, '--no-save', '--no-audit',
                            '--no-fund', 'three@0.184.0'], cwd=REPO, env=env, check=True)
    else:
        from venue import build_metaverse, viewer
        sdk, web, scene = build_metaverse(work/'metaverse',args.metaverse_ref,env)
        context = viewer(sdk,web,scene,env,share_url=args.share_url or default_viewer_url(),scene_seq=args.scene_seq)
        default_three = web/'node_modules/three/build'
    earth = (args.earth_dir or work/'earth').expanduser().resolve()
    if args.earth_dir:
        for name in NAMES:
            require(earth/name)
    elif '6' in args.ids:
        prepare(earth)
    three = (args.three_dir or default_three).expanduser().resolve()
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
        run_script('camera/session.mjs',{**env, 'CINEMA_VIEWER': address},params)
    if not args.scout:
        run_script('camera/verify.py',env,*args.ids,*(['--deep-lobby'] if args.deep_lobby else []))
        if set('01234567').issubset(args.ids):
            run_script('camera/contact.py',env)


def require(path):
    if not path.is_file():
        raise FileNotFoundError(f'Missing input {path}')
    return path


def frozen(work, output=None):
    edit = work/'edit'
    base = 'launch-keynote_'
    output = output or work/('frozen-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    if output.exists():
        raise FileExistsError(f'Frozen target already exists: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staging = Path(temp)/'media'
        staging.mkdir()
        sources = {
            **{name: edit/'feature'/f'{base}feature-2026_{size}.mp4' for size, name in FEATURE_MASTERS.items()},
            base+'virtual-launch-2026_cover.jpg':edit/'cover/v11_cover_master.jpg',
            base+'viral-teaser-2026_cover.jpg':edit/'cover/trailer-cover.jpg',
            base+RELEASE_TAG+'_chapters.vtt':edit/'feature/chapters.vtt',
            'chapters.vtt':edit/'feature/chapters.vtt',
        }
        for filename in TEASER_MASTERS.values():
            sources[filename] = edit/'trailer'/filename
        for mid, name in MODULE_MASTERS.items():
            for ext in ('mp4','jpg'):
                sources[Path(name).with_suffix('.'+ext).name] = edit/'modules'/f'{mid}.{ext}'
        for name,source in sources.items():
            shutil.copy2(require(source),staging/name)
        feature = read_json(edit/'feature/feature-manifest.json')
        for row in feature['modules']:
            row['file'] = MODULE_MASTERS[row['id']]
            row['thumbnail'] = Path(row['file']).with_suffix('.jpg').name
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


def edit(args, work, env, check_captions=True):
    seed = Path(env['CINEMA_SEED'])
    for filename in ('books/M09_mix.wav','trailer/teaser-premix.wav'):
        require(seed/filename)
    for i in range(1,10):
        require(seed/'audio/modules'/f'M{i:02d}_mix.wav')
    for key in ('c02','ui05'):
        archive_media(key,seed)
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
    if check_captions:
        files = sorted((work/'edit/feature').glob('launch-keynote_feature-*.mp4'))
        run_script('edit/captions.py',env,*files)
    result = frozen(work,output)
    print('Frozen media',result)
    return result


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


def catalog(as_json):
    hidden = tomllib.loads((REPO/'site.toml').read_text(encoding='utf-8')).get('books', {}).get('hide', [])
    films, hidden_films = [], []
    for spec in sorted(REPO.glob('books/*/films/*/film.json')):
        book, film = spec.parts[-4], spec.parent.name
        row = dict(book=book, id=film, title=read_json(spec)['title'], source=spec.relative_to(REPO).as_posix())
        if any(fnmatchcase(book, pattern) for pattern in hidden):
            hidden_films.append(dict(row, status='hidden_by_site_configuration'))
        else:
            films.append(dict(row, command=f'./tbook build films --book {book} --film {film}',
                              status='reproducible_in_repo'))
    masters = {
        **{f'Feature {size}': path for size, path in FEATURE_MASTERS.items()},
        **{f'Teaser {size}': path for size, path in TEASER_MASTERS.items()},
        **MODULE_MASTERS,
    }
    scores = [REPO/'books/launch-keynote/films/virtual-launch-2026/music/score.mp3',
              ASSETS/'trailer_score.mp3']
    archive = {media(ASSETS, key+'_') for key in ARCHIVAL_CLIP_IDS}
    prebuilt = sorted(path for path in ASSETS.glob('*.mp4') if path.is_file() and path not in archive)
    redesign_chapters = [
        dict(id='M03', title='M03 NyxID redesign', source='tools/project/cinema/redesign/m03_scene.html',
             command=f'python {PIPELINE} redesign', renderer='tools/project/cinema/redesign/render_cdp.mjs',
             status='program_in_repo_missing_external_stills', external_stills=list(STAGING_PNGS)),
    ]
    report = dict(
        video_count=len(films)+len(masters)+len(redesign_chapters)+len(archive)+len(prebuilt),
        book_films=films,
        cinema_masters=[dict(title=title, file=file, command=f'python {PIPELINE} build',
                             status='reproducible_in_repo') for title, file in masters.items()],
        redesign_chapters=redesign_chapters,
        archival_clips=[path.relative_to(REPO).as_posix() for path in sorted(archive)],
        scores=[require(path).relative_to(REPO).as_posix() for path in scores],
        prebuilt_asset_videos=[dict(file=path.relative_to(REPO).as_posix(),
                                   status='prebuilt_binary_missing_generator') for path in prebuilt],
        hidden_book_films=hidden_films,
        camera_input='Checked-in read-only online venue share (tools/project/cinema/specs/venue.json)',
    )
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    print(f"{report['video_count']} published or cinema video entries")
    sections = (
        ('Published book films', 'book_films'), ('Cinema masters', 'cinema_masters'),
        ('Redesign chapters', 'redesign_chapters'), ('Archival clips', 'archival_clips'),
        ('Scores', 'scores'), ('Prebuilt asset videos', 'prebuilt_asset_videos'),
        ('Hidden book films', 'hidden_book_films'),
    )
    for title, key in sections:
        rows = report[key]
        if key == 'prebuilt_asset_videos' and not rows:
            continue
        print(f'{title} ({len(rows)})')
        for row in rows:
            if isinstance(row, str):
                print(f'  {row}')
                continue
            fields = ('title', 'file', 'source', 'status', 'command')
            print('  ' + '  |  '.join(row[field] for field in fields if field in row))
            if 'external_stills' in row:
                print(f"    Bundled renderer: {row['renderer']}")
                print(f"    External staging PNGs ({len(row['external_stills'])}): " + ', '.join(row['external_stills']))
    print(f"Camera input: {report['camera_input']}")


def voice(args, work, env):
    output = (args.output or work/'seed').expanduser().resolve()
    options = ['--model-dir', args.model_dir.expanduser().resolve(), '--output', output]
    for name in ('score', 'trailer_score'):
        if path := getattr(args, name):
            options.extend(['--'+name.replace('_', '-'), path.expanduser().resolve()])
    run_script('audio_voice.py', env, *options, python=voice_python())
    return output


def redesign(args, work, env):
    options = ['--chapters', *args.chapters, '--out-root', (args.out_root or work/'redesign').expanduser().resolve(),
               '--model-dir', args.model_dir.expanduser().resolve()]
    if args.skip_audio:
        options.append('--skip-audio')
    if args.preview_frames is not None:
        options.extend(['--preview-frames', args.preview_frames])
    if args.no_gpu:
        options.append('--no-gpu')
    run_script('redesign/render.py', env, *options)


def verify(args, work, env):
    source = args.frozen_dir.resolve()
    output = (args.out_dir or work/'qa').resolve()
    options = [source, '--out-dir', output, '--jobs', args.jobs]
    for name in ('ocr_bin', 'audio_receipt'):
        if path := getattr(args, name):
            options.extend(['--'+name.replace('_', '-'), path.resolve()])
    run_script('edit/verify_master.py', env, *options)
    if not args.skip_captions:
        manifest = source/'feature-manifest.json'
        feature = read_json(manifest)['feature']
        run_script('edit/captions.py', env, '--manifest', manifest, '--out-dir', output,
                   *(source/feature[size]['file'] for size in FEATURE_MASTERS))


def verify_site(args, work, env):
    run_script('verify_site.mjs', env, '--url', args.url, '--out-dir',
               (args.out_dir or work/'qa/site').resolve(), '--github-token-env', args.github_token_env)


def build(args, work, env):
    work.mkdir(parents=True, exist_ok=True)
    capture_live(args, env)
    run_script('deep_assets/render.py', env)
    run_script('decks/decks.py', env)
    args.ids, args.scout, args.deep_lobby = TAKES, False, True
    camera(args, work, env)
    env['CINEMA_SEED'] = str(voice(args, work, env))
    env.pop('CINEMA_AUDIO_RECEIPT', None)
    args.frozen_dir = edit(args, work, env, check_captions=False)
    verify(args, work, env)
    if args.mount_local:
        mount_local(args)


def clean(args, work):
    if REPO.is_relative_to(work) or Path.home().resolve().is_relative_to(work):
        raise ValueError('Use a dedicated cinema work directory')
    generated = ('camera', 'decks', 'deep-assets', 'earth', 'edit', 'live-ui', 'qa',
                 'score', 'seed', 'sound-patch', 'three-runtime', 'live-stats.json')
    targets = [work/name for name in generated] + sorted(work.glob('frozen-*'))
    if args.book_out:
        targets.extend(spec.parent/'out' for spec in REPO.glob('books/*/films/*/film.json'))
    if args.site_media:
        site = REPO/'_site/cinema'
        for name in ('media', 'media-rc2', 'media-v03'):
            folder = site/name
            if folder.is_symlink():
                targets.append(folder)
            elif not site.is_symlink() and not site.parent.is_symlink() and folder.is_dir():
                targets.extend(path for path in folder.iterdir() if path.is_symlink())
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=REPO).split(b'\0')
    tracked = [REPO/os.fsdecode(path) for path in tracked if path]
    for path in targets:
        if not path.exists() and not path.is_symlink():
            continue
        if path.parent.resolve() != path.parent or any(
            entry.is_relative_to(path) or path.is_relative_to(entry) for entry in tracked
        ):
            continue
        print('Would remove' if args.dry_run else 'Remove', path)
        if not args.dry_run:
            if not path.is_symlink() and path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()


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
    gpu.add_argument('--gpu',choices=('auto','metal','gpu','vulkan','gl-egl','egl','swiftshader'),
                     default=os.environ.get('CINEMA_GPU') or 'auto')
    doc = sub.add_parser('doctor',parents=[parser_common])
    doc.add_argument('--dry-run',action='store_true')
    sub.add_parser('deep-assets',parents=[parser_common])
    deck = sub.add_parser('decks',parents=[seed,metrics])
    deck.add_argument('--number',type=int,choices=range(7))
    camera_options = argparse.ArgumentParser(add_help=False)
    camera_options.add_argument('--metaverse-ref',default='dev')
    camera_options.add_argument('--share-url',default=os.environ.get('CINEMA_METAVERSE_SHARE_URL'))
    camera_options.add_argument('--scene-seq',type=int)
    camera_options.add_argument('--viewer-url',default=os.environ.get('CINEMA_VIEWER_URL'))
    camera_options.add_argument('--local-venue',action='store_true',
                                help='Build and serve the local metaverse SDK instead of using the checked-in online venue')
    camera_options.add_argument('--three-dir',type=Path)
    camera_options.add_argument('--earth-dir',type=Path)
    cam = sub.add_parser('camera',parents=[parser_common,gpu,camera_options])
    cam.add_argument('--ids',nargs='+',choices=TAKES,default=TAKES)
    cam.add_argument('--scout',action='store_true')
    cam.add_argument('--deep-lobby',action='store_true',help='Also shoot the two v12 chapter-specific lobby plates')
    live_options = argparse.ArgumentParser(add_help=False)
    live_options.add_argument('--site-base',default=SITE_BASE)
    live_options.add_argument('--blocklist',type=Path)
    live = sub.add_parser('capture-live',parents=[parser_common,gpu,live_options])
    live.add_argument('--shot',action='append',choices=LIVE_SHOTS)
    sound = sub.add_parser('sound-patch',parents=[seed,metrics])
    for name in ('books-voice','trailer-voice','voice-model','books-text','trailer-text','feature-pcm',
                 'model-dir','voice-dir','feature-score'):
        sound.add_argument('--'+name,type=Path)
    sound.add_argument('--voice-command')
    jobs = argparse.ArgumentParser(add_help=False)
    jobs.add_argument('--jobs',type=int,choices=range(1,6),default=2)
    cutting = sub.add_parser('edit',parents=[seed,metrics,jobs])
    cutting.add_argument('--patched-audio',type=Path)
    cutting.add_argument('--output-dir',type=Path)
    mount = sub.add_parser('mount-local')
    mount.add_argument('frozen_dir',type=Path)
    mount.add_argument('--rc2-dir',type=Path)
    mount.add_argument('--v03-dir',type=Path)
    inventory = sub.add_parser('catalog')
    inventory.add_argument('--json',action='store_true')
    voice_options = argparse.ArgumentParser(add_help=False)
    voice_options.add_argument('--model-dir',type=Path,default=REPO/'.cache/film/models')
    voice_options.add_argument('--score',type=Path)
    voice_options.add_argument('--trailer-score',type=Path)
    narration = sub.add_parser('voice',parents=[parser_common,voice_options])
    narration.add_argument('--output',type=Path)
    redesigned = sub.add_parser('redesign', parents=[parser_common])
    redesigned.add_argument('--chapters', nargs='+', default=['M03'], choices=['M03'])
    redesigned.add_argument('--out-root', type=Path)
    redesigned.add_argument('--model-dir', type=Path, default=REPO/'.cache/film/models')
    redesigned.add_argument('--skip-audio', action='store_true')
    redesigned.add_argument('--preview-frames')
    redesigned.add_argument('--no-gpu', action='store_true')
    verify_options = argparse.ArgumentParser(add_help=False)
    verify_options.add_argument('--out-dir',type=Path)
    verify_options.add_argument('--ocr-bin',type=Path)
    verify_options.add_argument('--audio-receipt',type=Path)
    verify_options.add_argument('--skip-captions',action='store_true')
    inspection = sub.add_parser('verify',parents=[parser_common,jobs,verify_options])
    inspection.add_argument('frozen_dir',type=Path)
    site = sub.add_parser('verify-site',parents=[parser_common,gpu])
    site.add_argument('--url',default=SITE_BASE+'/cinema/')
    site.add_argument('--out-dir',type=Path)
    site.add_argument('--github-token-env',default='GH_TOKEN')
    production = sub.add_parser('build',parents=[parser_common,metrics,gpu,camera_options,
                                               live_options,voice_options,jobs,verify_options])
    production.add_argument('--output-dir',type=Path)
    production.add_argument('--mount-local',action='store_true')
    production.set_defaults(shot=None,output=None,patched_audio=None,rc2_dir=None,v03_dir=None)
    cleanup = sub.add_parser('clean',parents=[parser_common])
    for flag in ('--dry-run','--book-out','--site-media'):
        cleanup.add_argument(flag,action='store_true')
    return app


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command=='mount-local':
            mount_local(args)
            return 0
        if args.command=='catalog':
            catalog(args.json)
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
        elif args.command=='edit':
            edit(args,work,env)
        elif args.command=='voice':
            voice(args,work,env)
        elif args.command=='redesign':
            redesign(args,work,env)
        elif args.command=='verify':
            verify(args,work,env)
        elif args.command=='verify-site':
            env['CINEMA_GPU'] = args.gpu
            verify_site(args,work,env)
        elif args.command=='build':
            build(args,work,env)
        elif args.command=='clean':
            clean(args,work)
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:
        print('cinema:',error,file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())
