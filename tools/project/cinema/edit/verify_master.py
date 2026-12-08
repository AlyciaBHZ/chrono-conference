"""Check the 14 frozen cinema masters and write inspection receipts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import unicodedata

import cv2
import numpy as np
from PIL import Image, ImageDraw

from common import HERE, WORK, font, read_json
from master import writejson
from qa import digest, measure, probe, verify


FORMATS = {'1080p': (1920, 818), '720p': (1280, 546)}


def asset(root, name):
    if not name or Path(name).name != name or name in ('.', '..'):
        raise ValueError('Expected a filename in the frozen manifest')
    return root/name


def checksums(root, required):
    names = set()
    for row in (root/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  (.+)', row)
        if not match:
            raise ValueError('Malformed SHA256SUMS entry')
        expected, name = match.groups()
        if name in names or name == 'SHA256SUMS' or digest(asset(root, name)) != expected:
            raise ValueError(f'Invalid checksum entry for {name}')
        names.add(name)
    if not required <= names:
        raise ValueError(f'Missing SHA256SUMS entries: {sorted(required-names)}')
    return len(names)


def faststart(path):
    length = path.stat().st_size
    with path.open('rb') as file:
        while (start := file.tell()) + 8 <= length:
            size, kind = struct.unpack('>I4s', file.read(8))
            header = 8
            if size == 1:
                extended = file.read(8)
                if len(extended) != 8:
                    return False
                size, = struct.unpack('>Q', extended)
                header = 16
            elif size == 0:
                size = length - start
            if size < header or start + size > length:
                return False
            if kind in (b'moov', b'mdat'):
                return kind == b'moov'
            file.seek(start + size)
    return False


def clock(track, key):
    return int(track[key]) * Fraction(track['time_base'])


def chapter_joins(path, rows, chapters):
    for row, chapter in zip(rows, chapters, strict=True):
        expected = (Fraction(row['start_frame'], 30), Fraction(row['end_frame_exclusive'], 30),
                    row['id']+' · '+row['title_en'])
        actual = (clock(chapter, 'start'), clock(chapter, 'end'), chapter['tags']['title'])
        if actual != expected:
            raise ValueError(f'{path.name} chapter mismatch at {row["id"]}: {actual}')
    return [dict(id=row['id'], start_frame=row['start_frame'], end_frame=row['end_frame_exclusive'])
            for row in rows]


def motion_windows(path, starts, frames):
    if not starts:
        return []
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 2])
    try:
        scores = []
        for start in starts:
            first = round(start*30)
            cap.set(cv2.CAP_PROP_POS_FRAMES, first)
            window = []
            for _ in range(min(7, frames-first)):
                ok, bgr = cap.read()
                if not ok:
                    raise ValueError(f'Short motion window in {path.name} at {start:.3f}s')
                gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
                window.append(cv2.resize(gray, (480, 204), interpolation=cv2.INTER_AREA))
            samples = np.asarray(window, dtype=np.int16)
            delta = np.abs(samples[1:]-samples[:1]).reshape(-1, 17, 12, 30, 16).mean(axis=(2, 4))
            scores.append(dict(start_s=start, peak_tile_luma_delta=round(float(delta.max(initial=0)), 4)))
        return scores
    finally:
        cap.release()


def scan_frames(path, frames, work):
    with tempfile.TemporaryDirectory(dir=work) as temp:
        gray = Path(temp)/'luma.y'
        scan = subprocess.run([
            'ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-xerror', '-threads', '3', '-i', path,
            '-filter_complex_threads', '2', '-filter_complex',
            '[0:v]blackframe=amount=98:threshold=23,freezedetect=n=-75dB:d=0.2,split[full][luma];'
            '[luma]extractplanes=y,scale=160:68:flags=area[low]',
            '-map', '[full]', '-c:v', 'rawvideo', '-threads', '1', '-fps_mode', 'passthrough',
            '-enc_time_base', '1/48000', '-f', 'framehash', '-hash', 'md5', '-',
            '-map', '[low]', '-c:v', 'rawvideo', '-threads', '1', '-fps_mode', 'passthrough',
            '-f', 'rawvideo', gray,
        ], capture_output=True, text=True, check=True)
        rows = [line.split(',') for line in scan.stdout.splitlines() if line and not line.startswith('#')]
        if len(rows) != frames or any(int(row[2]) != i*1600 or int(row[3]) != 1600 for i, row in enumerate(rows)):
            raise ValueError(f'Decoded frame cadence differs in {path.name}')
        pixels = np.memmap(gray, dtype='u1', mode='r').reshape(frames, -1)
        blank = np.flatnonzero(np.ptp(pixels, axis=1) <= 2).tolist()
        del pixels
    black = list(map(int, re.findall(r'Parsed_blackframe[^\n]+frame:(\d+)', scan.stderr)))
    starts = [float(s) for s in re.findall(r'Parsed_freezedetect[^\n]+freeze_start: ([0-9.]+)', scan.stderr)]
    scores = motion_windows(path, starts, frames)
    seen = set()
    duplicates = []
    for i, row in enumerate(rows):
        key = row[-1].strip()
        if key in seen:
            duplicates.append(i)
        seen.add(key)
    return dict(decoded_cfr=True, black_frames=black, blank_frames=blank, duplicate_frames=duplicates,
                low_motion_candidates=scores, frozen_windows_seconds=[
                    row['start_s'] for row in scores if row['peak_tile_luma_delta'] <= .25
                ])


def scan(path, w, h, frames, chapter_rows, work):
    info = probe(path)
    result = verify(path, w, h, frames, info=info)
    video = next(row for row in info['streams'] if row['codec_type'] == 'video')
    audio = next(row for row in info['streams'] if row['codec_type'] == 'audio')
    if video['codec_name'] != 'h264':
        raise ValueError(f'Expected H.264 in {path.name}')
    start = clock(audio, 'start_pts') - clock(video, 'start_pts')
    end = start + clock(audio, 'duration_ts') - clock(video, 'duration_ts')
    levels = measure(path)
    result.update(scan_frames(path, frames, work), faststart=faststart(path),
                  chapter_joins=chapter_joins(path, chapter_rows, info.get('chapters', [])),
                  integrated_lufs=float(levels['input_i']), true_peak_dbtp=float(levels['input_tp']),
                  av_start_delta_ms=float(start)*1000, av_end_delta_ms=float(end)*1000)
    defective = ('black_frames', 'blank_frames', 'duplicate_frames', 'frozen_windows_seconds',
                 'av_start_delta_ms', 'av_end_delta_ms')
    result['passed'] = (not any(result[key] for key in defective) and result['faststart']
                        and -14.8 <= result['integrated_lufs'] <= -13.2 and result['true_peak_dbtp'] < -1.2)
    print(path.name, 'passed' if result['passed'] else 'failed', flush=True)
    return result


def extract(movie, frame, output):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{frame/30:.9f}', '-threads', '2',
                    '-i', movie, '-map', '0:v', '-frames:v', '1', '-q:v', '2', output], check=True)
    if not output.is_file():
        raise FileNotFoundError(output)
    return output


def contact(paths, output, columns):
    w, h = 480, 205
    sheet = Image.new('RGB', (columns*w, ((len(paths)+columns-1)//columns)*(h+35)), '#091320')
    draw = ImageDraw.Draw(sheet)
    label_font = font(17, 'mono')
    for i, path in enumerate(paths):
        x, y = i%columns*w, i//columns*(h+35)
        with Image.open(path) as frame:
            sheet.paste(frame.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        draw.text((x+10, y+h+7), path.stem, fill='#DAF1FC', font=label_font)
    sheet.save(output, quality=92)


def ocr_findings(lines, blocked):
    findings = []
    for index, line in enumerate(lines):
        normalized = unicodedata.normalize('NFKC', line).lower()
        words = re.findall(r'[^\W_]+', normalized)
        terms = set()
        for i in range(len(words)):
            for n in range(1, min(4, len(words)-i)+1):
                word = ''.join(words[i:i+n])
                for piece in (word, re.sub(r'\d[^\W_]*$', '', word)):
                    if piece:
                        terms.add(hashlib.sha256(piece.encode()).hexdigest())
        stale = re.findall(r'(?<!\d)(?:135|19[,. ]?022|1[,. ]?103|3[,. ]?081)(?!\d)', normalized)
        contacts = re.findall(r'\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|[/\\](?:users|home)[/\\][\w.-]+|'
                              r'\b[\w-]+\.(?:local|internal)\b', normalized)
        private = any(value != 'contact@chrono-ai.fun' for value in contacts)
        if terms & blocked or stale or private:
            findings.append(dict(line=index+1, blocked_sha256=sorted(terms & blocked),
                                 stale_counts=stale, private_address=private))
    return findings


def ocr(binary, stills):
    blocklist = read_json(HERE/'blocked-sha256.json')
    blocked = {value for group in blocklist.values() if isinstance(group, list) for value in group}
    hits = []
    for i in range(0, len(stills), 24):
        batch = stills[i:i+24]
        text = json.loads(subprocess.check_output([binary, *batch]))
        if set(text) != {str(path) for path in batch}:
            raise ValueError('OCR returned an incomplete batch')
        for path, lines in text.items():
            if findings := ocr_findings(lines, blocked):
                hits.append(dict(frame=Path(path).name, findings=findings))
    return hits


def pictures(root, feature, teaser, output, binary, jobs):
    feature_frames = [row['start_frame']+round(f*row['frame_count'])
                      for row in feature['modules'] for f in (.15, .50, .85)]
    for row in feature['modules']:
        for cue in row['cues']:
            if row['id'] in ('M07', 'M09') and cue['id'] in ('M07-08', 'M09-07', 'M09-08', 'M09-10'):
                feature_frames.append(row['start_frame']+(cue['start_frame']+cue['end_frame_exclusive'])//2)
    feature_frames = sorted(set(feature_frames+[27, feature['frame_count']-22]))
    teaser_frames = sorted(set([1940, 1996, 2082, 2218]+[
        (cue['start']+cue['end'])//3200 for cue in teaser['cues'] if cue['id'] != 'T11b'
    ]))
    groups = [
        ('feature', feature['feature']['1080p'], feature_frames, 36, 6, 17, 180),
        ('teaser', teaser['formats']['1080p'], teaser_frames, 16, 4, 11, 45),
    ]
    stills = []
    with tempfile.TemporaryDirectory(dir=output) as temp, ThreadPoolExecutor(jobs) as pool:
        for label, manifest, frames, count, columns, start, step in groups:
            movie = asset(root, manifest['file'])
            length = manifest['frame_count']
            if len(frames) != count or not all(0 <= frame < length for frame in frames):
                raise ValueError(f'Invalid {label} contact sheet frames')
            indices = frames.copy()
            if binary:
                indices.extend(sorted(set(range(start, length, step))-set(frames)))
            tasks = [pool.submit(extract, movie, i, Path(temp)/f'{label}-{i:05d}.jpg') for i in indices]
            images = [task.result() for task in tasks]
            contact(images[:count], output/f'{label}-{count}frames.jpg', columns)
            stills.extend(images)
        if binary:
            artwork = sorted(root.glob('*.jpg'))
            return dict(status='scanned', sampled_movie_frames=len(stills), sampled_images=len(artwork),
                        findings=ocr(binary, stills+artwork))
    return dict(status='skipped', findings=[])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frozen_dir', type=Path)
    parser.add_argument('--out-dir', type=Path, default=WORK/'qa')
    parser.add_argument('--ocr-bin', type=Path, help='Executable reading image paths and returning JSON by path')
    parser.add_argument('--audio-receipt', type=Path)
    parser.add_argument('--jobs', type=int, choices=range(1, 6), default=2)
    args = parser.parse_args(argv)
    root, output = args.frozen_dir.resolve(), args.out_dir.resolve()
    feature = read_json(root/'feature-manifest.json')
    teaser = read_json(root/'trailer-manifest.json')
    chapters = feature['modules']
    if [row['id'] for row in chapters] != [f'M{i:02d}' for i in range(1, 11)]:
        raise ValueError('Expected chapter manifests M01 through M10')
    boundary = 0
    for row in chapters:
        if row['start_frame'] != boundary or row['frame_count'] <= 0:
            raise ValueError(f"Non-contiguous chapter {row['id']}")
        boundary += row['frame_count']
        if row['end_frame_exclusive'] != boundary:
            raise ValueError(f"Invalid chapter end for {row['id']}")
    if boundary != feature['frame_count']:
        raise ValueError('Feature length differs from its chapters')
    videos = [(asset(root, row['file']), 1920, 818, row['frame_count'], []) for row in chapters]
    for manifest, rows in ((feature['feature'], chapters), (teaser['formats'], [])):
        if manifest.keys() != FORMATS.keys():
            raise ValueError('Expected 1080p and 720p deliverables')
        for size, (width, height) in FORMATS.items():
            item = manifest[size]
            if rows and item['frame_count'] != boundary:
                raise ValueError(f'Feature {size} length differs from its chapters')
            videos.append((asset(root, item['file']), width, height, item['frame_count'], rows))
    names = {path.name for path, *_ in videos}
    if len(names) != 14 or names != {path.name for path in root.glob('*.mp4')}:
        raise ValueError('Expected exactly the 14 MP4s named by the manifests')
    verified = checksums(root, names | {'feature-manifest.json', 'trailer-manifest.json'})
    output.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.jobs) as pool:
        files = [pool.submit(scan, *job, output) for job in videos]
        reports = [job.result() for job in files]
    inspection = pictures(root, feature, teaser, output, args.ocr_bin, args.jobs)
    report = dict(files=reports, ocr=inspection, sha256_verified=verified,
                  failures=[row['file'] for row in reports if not row['passed']])
    if args.audio_receipt:
        audio = read_json(args.audio_receipt)
        report['audio'] = {
            cue: {key: row[key] for key in ('playback_speed', 'cue_tail_padding_samples') if key in row}
            for cue, row in audio.items()
        }
    writejson(output/'master-qa.json', report)
    print(f'Checked {len(reports)} MP4s and {verified} checksums. OCR {inspection["status"]}.')
    return int(bool(report['failures'] or inspection['findings']))


if __name__ == '__main__':
    raise SystemExit(main())
