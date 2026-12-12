"""Paths and input contracts shared by the cinema stages."""
import importlib.metadata
import json
import os
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LIVE = 'https://live.trureturing.org/'
BOOKS = 'https://books.trureturing.org/'
TILES = 'https://tiles.openfreemap.org/planet'
METAVERSE = 'https://github.com/ChronoAIProject/chrono-metaverse.git'
WORK = Path(os.environ.get('CINEMA_WORK', REPO / '.cache' / 'cinema')).resolve()
SEED = Path(os.environ.get('CINEMA_SEED', WORK / 'seed')).resolve()
ASSETS = HERE/'assets'
SPECS = HERE/'specs'
TIMINGS = {
    'feature': ('audio/modular-timings.json', 'modular-timings.json'),
    'books': ('books/m09-timeline.json', 'm09-timeline.json'),
    'trailer': ('trailer/edit.json', 'trailer-edit.json'),
}

FONT_FILES = {
    'zh': ('NotoSansSC-Regular.otf', 'NotoSansSC-Regular.ttf'),
    'mono': ('JetBrainsMono-Regular.ttf',),
    'head': ('ChakraPetch-Bold.ttf',),
    'sans': ('ChakraPetch-SemiBold.ttf', 'ChakraPetch-Regular.ttf'),
    'thin': ('ChakraPetch-Medium.ttf', 'ChakraPetch-Regular.ttf'),
}
MAC_FONTS = {
    'zh': ('PingFang.ttc', 'Hiragino Sans GB.ttc'), 'mono': ('Menlo.ttc',),
    'head': ('Supplemental/Arial Bold.ttf',), 'sans': ('Supplemental/Arial.ttf',),
    'thin': ('Supplemental/Arial.ttf',),
}
LINUX_FONTS = {'zh': 'Noto Sans CJK SC:lang=zh-cn', 'mono': 'monospace',
               'head': 'sans:bold', 'sans': 'sans', 'thin': 'sans'}


def first_file(paths):
    return next((p for p in paths if p.is_file()), None)


@lru_cache
def font_path(role, repo=REPO, platform=sys.platform):
    result = first_file(repo / '.cache' / 'fonts' / name for name in FONT_FILES[role])
    if result:
        return result
    if platform == 'darwin':
        result = first_file(Path('/System/Library/Fonts') / name for name in MAC_FONTS[role])
    elif shutil.which('fc-match'):
        fmt = '%{file}\n%{lang}'
        match = subprocess.run(['fc-match', '-f', fmt, LINUX_FONTS[role]],
                               capture_output=True, text=True, check=True).stdout.splitlines()
        if match and (role != 'zh' or (len(match) > 1 and any(lang.startswith('zh') for lang in match[1].split('|')))):
            result = first_file([Path(match[0])])
    if result is None:
        raise FileNotFoundError(f'Font for {role} missing. Run tools/fetch-fonts.sh.')
    return result


@lru_cache
def font(size, role='head'):
    from PIL import ImageFont
    return ImageFont.truetype(str(font_path(role)), size)


def chrome_path(platform=sys.platform, env=os.environ):
    if env.get('CHROME_BIN'):
        path = Path(env['CHROME_BIN']).expanduser().resolve()
        if not path.is_file() or not os.access(path, os.X_OK):
            raise FileNotFoundError(f'CHROME_BIN is not executable: {path}')
        return path
    if platform == 'darwin':
        for folder in (Path('/Applications'), Path.home() / 'Applications'):
            for app in sorted(folder.glob('*Chrome.app'))+list(folder.glob('Chromium.app')):
                path = app / 'Contents' / 'MacOS' / app.stem
                if path.is_file() and os.access(path, os.X_OK):
                    return path
    for name in ('chrome','chromium','chromium-browser'):
        path = shutil.which(name,path=env.get('PATH'))
        if path:
            return Path(path)
    for folder in os.get_exec_path(env):
        for pattern in ('*-chrome-stable','*-chrome'):
            for path in sorted(Path(folder).glob(pattern)):
                if path.is_file() and os.access(path,os.X_OK):
                    return path
    return None  # Use the browser installed by Playwright.


def media(folder, prefix):
    folder = Path(folder)
    files = sorted(p for p in folder.glob(prefix+'*.mp4') if not p.name.endswith('.partial.mp4'))
    if len(files) != 1:
        raise ValueError(f'Expected one {prefix}*.mp4 in {folder}, found {len(files)}')
    return files[0]


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def voice_python():
    cached = REPO/'.cache/film/venv/bin/python'
    if not cached.is_file():
        return sys.executable
    requirements = REPO/'theme/film/requirements.txt'
    packages = [line.split('==', 1)[0] for line in requirements.read_text().splitlines() if '==' in line]
    try:
        for package in packages:
            importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return str(cached)
    return sys.executable


def timing(scope, seed=SEED):
    legacy, bundled = TIMINGS[scope]
    original = seed/legacy
    return read_json(original if original.is_file() else SPECS/bundled)


def archive_media(key, seed=SEED):
    if any((seed/'archive').glob(key+'_*.mp4')):
        return media(seed/'archive', key+'_')
    return media(ASSETS, key+'_')


def metric(section, key, default=None):
    paths = [Path(name) for key in ('CINEMA_LIVE_STATS', 'CINEMA_METRICS')
             if (name := os.environ.get(key))]
    for path in (*paths, SPECS/'metrics.json'):
        if path.is_file():
            value = read_json(path).get(section, {}).get(key)
            if value is not None:
                return value
    if default is None:
        raise ValueError(f'Missing cinema metric {section}.{key}')
    return default


def label_count(value):
    return f'{int(value):,}'


def safe_ref(value):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._/-]*', value) or '..' in value:
        raise ValueError(f'Invalid metaverse ref: {value}')
    return value
