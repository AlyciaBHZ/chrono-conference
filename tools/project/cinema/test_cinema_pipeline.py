import ast
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unicodedata
import unittest
from unittest.mock import patch

import numpy as np

import common
import pipeline
from camera.verify import motion_spikes, scene_delta
from sound import books_gain, insert, voice_envelope

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'edit'))
try:
    import edit as picture
    from build_feature import mix_chapters
finally:
    sys.path.pop(0)

SHOTS = {
    'v11_s01_daylight_entry_easter_egg':900,
    'v11_screen1_lobby_nyxid':480,
    'v11_screen1_lobby_ornn_heca':420,
    'v11_screen2_arena_spatial':420,
    'v11_screen2_arena_ops':420,
    'v11_screen3_bay_nyxbot':480,
    'v11_s07_sapphire_earth_ascent':540,
    'v11_screen4_orbit_omega':480,
}
ORIGINAL_SHA256 = {
    'path.mjs':'475b3760ebbd8e9ae0e7483449397071540c51185592f5d41a5a8d75d6603faf',
    'flight.mjs':'fd20863251474a479141d919d78fb7763d5ab962a0b78c34fd5d90bbdc45a4b2',
    'curves.mjs':'b6eaacaac8c93b47cdc9a39157d69d9979ea37e1114027144a2286c45bf9df4d',
}


class CameraTests(unittest.TestCase):
    def test_projected_cut_keeps_venue_motion_check_active(self):
        state = {'projected': [{'corners': [[25,26,0],[75,26,0],[75,76,0],[25,76,0]]}]}
        change = np.full((20,20), 1.)
        change[6:15,6:15] = 90
        self.assertTrue(motion_spikes([1.] * 10 + [change.mean()] + [1.] * 10))
        self.assertEqual(scene_delta(change, state, state), 1.)
        change[:, :4] = 70
        self.assertTrue(motion_spikes([1.] * 10 + [scene_delta(change, state, state)] + [1.] * 10))

    def test_all_v11_paths_and_frame_counts(self):
        source = (HERE/'camera/path.mjs').read_text()
        matches = re.findall(r"\['(v11_\w+)',\d+,(\d+),",source)
        self.assertEqual(dict((name,int(frames)) for name,frames in matches),SHOTS)
        self.assertEqual(len(matches),8)

    def test_wall_repaint_is_legacy_only_and_uses_native_robots(self):
        source = (HERE/'camera/look.mjs').read_text()
        legacy_guard = (
            r'if\s*\(\s*wallOriginal\.image\.width\s*<=\s*420\s*&&\s*'
            r'wallOriginal\.image\.height\s*<=\s*300\s*\)\s*\{'
        )
        before_guard, guarded = re.split(legacy_guard, source, maxsplit=1)
        legacy, modern = re.split(r'\}\s*else\s*\{', guarded, maxsplit=1)
        self.assertIn('new T.CanvasTexture(poster)', legacy)
        self.assertEqual(legacy.count('mat.map=texture'), 1)
        self.assertNotIn('mat.map=texture', before_guard + modern)
        self.assertNotIn('new T.CanvasTexture(poster)', before_guard + modern)
        self.assertIn('mat.map.anisotropy = Math.min(12, v.renderer.capabilities.getMaxAnisotropy())', modern)
        self.assertIn('mat.needsUpdate = true', modern)
        self.assertNotIn('serviceBot', source)

    def test_original_path_flight_and_curve_sources(self):
        for filename,expected in ORIGINAL_SHA256.items():
            with self.subTest(filename=filename):
                self.assertEqual(hashlib.sha256((HERE/'camera'/filename).read_bytes()).hexdigest(),expected)


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.source = np.full((1080,1920,3),(11,105,210),np.uint8)
        self.source[:,0:96] = (60,90,180)
        self.source[-36:] = (10,70,165)
        self.source[:,1824:] = (80,120,160)
        self.source[:36] = (10,130,210)

    def test_aperture_retains_all_edges_above_caption_well(self):
        frame = picture.aperture(self.source,True)
        self.assertEqual(frame.shape,(818,1920,3))
        self.assertTrue(np.all(frame[696:]==(238,241,244)))
        self.assertTrue(np.all(frame[:696,340]==(207,211,214)))
        self.assertTrue(np.all(frame[:696,1579]==(207,211,214)))
        self.assertTrue(np.all(frame[200,341]==self.source[200,0]))
        self.assertTrue(np.all(frame[200,1578]==self.source[200,-1]))
        self.assertTrue(np.all(frame[0,960]==self.source[0,960]))
        self.assertTrue(np.all(frame[695,960]==self.source[-1,960]))

    def test_track_moves_full_aperture_by_linear_subpixels_without_vertical_motion(self):
        source = np.zeros_like(self.source)
        for offset in (-75,-.75,0,.25,.5,32):
            with self.subTest(offset=offset):
                frame = picture.track_ui(source,True,offset)
                weights = 238-frame[300,:,0].astype(float)
                centroid = np.average(np.arange(1920),weights=weights)
                self.assertAlmostEqual(centroid,341+(1238-1)/2+offset,delta=.01)
                self.assertTrue(np.all(frame[:696]==frame[300]))
                self.assertTrue(np.all(frame[696:]==(238,241,244)))

    def test_deck_fixed_full_width(self):
        for night,matte in [(False,(238,241,244)),(True,(14,8,5))]:
            image = picture.framed_deck(self.source,night)
            outer = np.all(image==matte,axis=2)
            self.assertFalse(outer[:696,143:1777].any())
            self.assertTrue(outer[696:].all() and outer[:696,:143].all() and outer[:696,1777:].all())

    def test_edit_geometry_has_no_periodic_motion_calls(self):
        for name in ('edit.py','assemble.py','m09_edit.py','books_shot.py'):
            tree = ast.parse((HERE/'edit'/name).read_text())
            calls = [node.func.attr for node in ast.walk(tree)
                     if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)]
            self.assertTrue({'sin','cos','tan'}.isdisjoint(calls),name)


class ResolverTests(unittest.TestCase):
    def tearDown(self):
        common.font_path.cache_clear()

    def test_chrome_override_wins(self):
        with patch.object(Path,'is_file',return_value=True), patch.object(os,'access',return_value=True), \
                patch.object(common.shutil,'which') as which:
            browser = common.chrome_path('linux',{'CHROME_BIN':'/opt/browser'})
            self.assertEqual(browser,Path('/opt/browser'))
            which.assert_not_called()

    def test_macos_app_and_linux_path(self):
        app = Path('/Applications/Chromium.app')
        def glob(folder,pattern):
            return iter([app] if folder==app.parent and pattern==app.name else [])
        with patch.object(Path,'glob',glob), patch.object(Path,'is_file',return_value=True), \
                patch.object(os,'access',return_value=True):
            self.assertEqual(common.chrome_path('darwin',{}),app/'Contents/MacOS/Chromium')
        with patch.object(common.shutil,'which',side_effect=[None,'/opt/bin/chromium']) as which:
            self.assertEqual(common.chrome_path('linux',{'PATH':'/opt/bin'}),Path('/opt/bin/chromium'))
            which.assert_called_with('chromium',path='/opt/bin')

    def test_missing_system_browser_delegates_to_playwright(self):
        with patch.object(common.shutil,'which',return_value=None),patch.object(Path,'glob',return_value=iter(())):
            self.assertIsNone(common.chrome_path('linux',{'PATH':'/opt/bin'}))

    def test_project_font_precedes_system(self):
        path = Path('/checkout/.cache/fonts/NotoSansSC-Regular.otf')
        with patch.object(Path,'is_file',lambda candidate:candidate==path), \
                patch.object(common.subprocess,'run') as run:
            self.assertEqual(common.font_path('zh',Path('/checkout'),'linux'),path)
            run.assert_not_called()

    def test_font_fallback_requires_cjk_on_linux(self):
        available = Path('/fonts/test.otf')
        with patch.object(Path,'is_file',lambda path:path==available), \
                patch.object(common.shutil,'which',return_value='/bin/fc-match'), \
                patch.object(common.subprocess,'run',return_value=SimpleNamespace(stdout=f'{available}\nen|zh-cn')) as run:
            self.assertEqual(common.font_path('zh',Path('/other'),'linux'),available)
            self.assertEqual(run.call_args.args[0][0],'fc-match')
            self.assertTrue(run.call_args.kwargs['check'])

    def test_font_macos_fallback(self):
        font = Path('/System/Library/Fonts/Menlo.ttc')
        with patch.object(Path,'is_file',lambda path:path==font):
            self.assertEqual(common.font_path('mono',Path('/checkout'),'darwin'),font)


class PipelineTests(unittest.TestCase):
    def test_cli_commands_and_defaults(self):
        parser = pipeline.parser()
        for name in ('doctor','deep-assets','decks','camera','capture-live','sound-patch','edit'):
            self.assertEqual(parser.parse_args([name]).command,name)
        self.assertEqual(parser.parse_args(['mount-local','frozen-cut']).frozen_dir,Path('frozen-cut'))
        self.assertEqual(parser.parse_args(['camera']).metaverse_ref,'dev')
        self.assertEqual(parser.parse_args(['camera']).ids,[str(index) for index in range(11)])
        self.assertEqual(parser.parse_args(['capture-live']).site_base,pipeline.SITE_BASE)
        self.assertEqual(parser.parse_args(['capture-live','--shot','obs','--shot','books']).shot,['obs','books'])

    def test_mount_local_uses_release_names_for_frozen_media(self):
        release = 'v0.5.0-rc.1'
        prefix = f'https://github.com/ChronoAIProject/chrono-conference/releases/download/{release}/'
        video = f'launch-keynote_{release}_M01.mp4'
        thumbnail = f'launch-keynote_{release}_M01.jpg'
        chapters = f'launch-keynote_{release}_chapters.vtt'
        for source_tag in (release, 'v0.4.0-rc.3'):
            with self.subTest(source_tag=source_tag), TemporaryDirectory() as temp:
                repo = Path(temp)
                static = repo/'static/cinema'
                static.mkdir(parents=True)
                catalog = [{'id': 'M01', 'file': prefix+video, 'thumbnail': prefix+thumbnail}]
                (static/'index.html').write_text(
                    f'<a href="{prefix}{chapters}">Chapters</a>\nconst modules = {json.dumps(catalog)};',
                    encoding='utf-8',
                )
                source = repo/'frozen-cut'
                source.mkdir()
                paths = {
                    video: source/video.replace(release, source_tag),
                    thumbnail: source/thumbnail.replace(release, source_tag),
                    chapters: source/(chapters if source_tag==release else 'chapters.vtt'),
                }
                for path in paths.values():
                    path.touch()
                clock = dict(id='M01', start_frame=0, end_frame_exclusive=31, frame_count=31,
                             file=paths[video].name, thumbnail=paths[thumbnail].name)
                (source/'feature-manifest.json').write_text(json.dumps({'modules': [clock]}), encoding='utf-8')
                with patch.object(pipeline, 'REPO', repo), redirect_stdout(io.StringIO()):
                    status = pipeline.main(['mount-local', str(source)])
                self.assertEqual(status, 0)
                dest = repo/'_site/cinema'
                page = (dest/'index.html').read_text(encoding='utf-8')
                for name, path in paths.items():
                    self.assertIn('./media/'+name, page)
                    link = dest/'media'/name
                    self.assertTrue(link.is_symlink())
                    self.assertEqual(link.resolve(strict=True), path.resolve(strict=True))
                modules = json.loads(re.search(r'const modules = (\[.*?\]);', page, re.S)[1])
                self.assertEqual(modules[0]['end_s'], 31/30)

    def test_doctor_dry_run_executes_no_probes(self):
        out = io.StringIO()
        with redirect_stdout(out), patch.object(pipeline.subprocess,'run') as cli, \
                patch.object(pipeline,'urlopen') as network, patch.object(pipeline,'chrome_path') as chrome, \
                patch.object(pipeline,'font_path') as fonts:
            status = pipeline.main(['doctor','--dry-run'])
        self.assertEqual(status,0)
        self.assertIn('would check ffmpeg',out.getvalue())
        self.assertIn('WebGL 2',out.getvalue())
        for mock in (cli,network,chrome,fonts):
            mock.assert_not_called()

    def test_capture_invokes_exact_selected_grading(self):
        with patch.object(pipeline.subprocess,'run') as cli, patch.object(pipeline,'chrome_path',return_value=None):
            self.assertEqual(pipeline.main(['capture-live','--shot','arena','--shot','books']),0)
        capture,grade = [call.args[0] for call in cli.call_args_list]
        self.assertEqual(capture,['node',HERE/'production/capture.mjs','arena','books'])
        self.assertEqual(grade,[sys.executable,HERE/'production/conform.py','2'])
        self.assertTrue(all(call.kwargs['check'] for call in cli.call_args_list))

    def test_encoder_failure_propagates(self):
        failure = subprocess.CalledProcessError(9,['node'])
        with redirect_stderr(io.StringIO()), patch.object(pipeline.subprocess,'run',side_effect=failure), \
                patch.object(pipeline,'chrome_path',return_value=None):
            self.assertEqual(pipeline.main(['capture-live','--shot','v4']),1)


class SoundTests(unittest.TestCase):
    def test_taiji_feature_audio_keeps_the_first_sample_and_full_chapter(self):
        books = np.full((3200,2), .125, dtype='f4')
        taiji = np.linspace(-.25, .25, 6400, dtype='f4').reshape(-1,2)
        rows = [{'id': 'M09', 'cues': [{'end': 1200}]},
                {'id': 'M10', 'cues': [{'end': 1600}]}]
        mixed = mix_chapters([books,taiji],rows)
        np.testing.assert_array_equal(mixed[len(books):],taiji)
        np.testing.assert_array_equal(mixed[:len(books)-960],books[:-960])
        np.testing.assert_array_equal(mixed[len(books)-1],taiji[0])

    def test_books_caption_override_cannot_reach_taiji_united(self):
        books_caption = {'en': 'Violet: paper proofs.', 'zh': '紫标书面证明。'}
        taiji_caption = {'en': 'We build glory together.', 'zh': '与智能体共创荣耀。'}
        taiji = {'id': 'M09', 'title': 'Taiji United', 'cues': [
            {'id': 'M09-07', **taiji_caption}
        ]}
        books = {'id': 'M09', 'title': 'Books', 'cues': [
            {'id': 'M09-07', 'en': 'Books', 'zh': '书籍'}
        ]}
        self.addCleanup(picture.modules.cache_clear)
        with patch.object(picture,'timing',return_value={'modules': [taiji]}), \
                patch.object(picture,'revised_captions',return_value={'M09-07': {'caption': books_caption}}):
            self.assertEqual(picture.modules()[-1]['cues'][0], {'id': 'M09-07', **taiji_caption})
            self.assertEqual(picture.update_captions(books, 'books')['cues'][0], {'id': 'M09-07', **books_caption})

    def test_voice_envelope_recovers_gain_under_ducking_and_limiting(self):
        rng = np.random.default_rng(42)
        score = rng.uniform(-.3,.3,(4800,2)).astype('f4')
        prior = rng.uniform(-.2,.2,len(score)).astype('f4')
        duck = np.linspace(.15,.9,len(score),dtype='f4')
        gain = np.linspace(1.8,1.25,len(score),dtype='f4')
        bed = score*duck[:,None]
        mix = bed+(prior*gain)[:,None]
        recovered = voice_envelope(score,mix,prior)
        np.testing.assert_allclose(mix-(prior*recovered)[:,None],bed,atol=3e-5)

    def test_replacement_requires_positive_tail_padding(self):
        mix = np.zeros((128,2),dtype='f4')
        dry = np.ones(64,dtype='f4')
        with self.assertRaisesRegex(ValueError,'1.000x'):
            insert(mix,20,84,dry,dry,1,1)
        self.assertFalse(mix.any())

    def test_residual_gain_and_surgical_replacement(self):
        random = np.random.default_rng(12)
        score = random.uniform(-.4,.4,(4000,2)).astype('f4')
        prior_voice = random.uniform(-.2,.2,2400).astype('f4')
        revised_voice = random.uniform(-.2,.2,1100).astype('f4')
        dry = score*.61
        source = dry.copy()
        start,end = 363,2763
        source[start:end] += prior_voice[:,None]*.85
        result = source.copy()
        gain,error = books_gain(score[start:end],result[start:end],prior_voice)
        self.assertAlmostEqual(gain,.85,places=6)
        self.assertLess(error,1e-6)
        note = insert(result,start,end,prior_voice,revised_voice,gain,gain)
        self.assertEqual(note['playback_speed'],1.)
        np.testing.assert_array_equal(result[:start],source[:start])
        np.testing.assert_array_equal(result[end:],source[end:])
        np.testing.assert_allclose(result[start+len(revised_voice):end],dry[start+len(revised_voice):end],atol=1e-7)
        np.testing.assert_allclose(result[start:start+len(revised_voice)],
                                   dry[start:start+len(revised_voice)]+revised_voice[:,None]*.85,atol=1e-7)


class CleanlinessTests(unittest.TestCase):
    def test_source_tree_has_only_registered_media_and_no_blocked_identifiers(self):
        blocked = set(json.loads((HERE/'blocked-sha256.json').read_text())['source'])
        registry = json.loads((common.REPO/'.chrono-harness/filemap.project.json').read_text())['files']
        assets = {common.REPO/row['path'] for row in registry if row['verification']['role']=='data'}
        home_prefixes = ('/'+'Users'+'/', '/'+'home'+'/', '/'+'private'+'/tmp/')
        for path in sorted(HERE.rglob('*')):
            if not path.is_file() or '__pycache__' in path.parts:
                continue
            with self.subTest(path=path.relative_to(HERE)):
                if path.suffix.lower() in {'.mp4','.mp3','.wav','.jpg','.png','.ttf','.onnx'}:
                    self.assertEqual(path.parent,HERE/'assets')
                    self.assertIn(path,assets)
                    continue
                source = unicodedata.normalize('NFKC',path.read_text(encoding='utf-8')).lower()
                self.assertNotIn('\0',source)
                for prefix in home_prefixes:
                    self.assertIsNone(re.search(r'(?<![\w/])'+re.escape(prefix.lower()),source), str(path))
                for line_number,line in enumerate(source.splitlines(),1):
                    words = re.findall(r'[^\W_]+',line)
                    for i in range(len(words)):
                        for n in range(1,min(4,len(words)-i)+1):
                            term = ''.join(words[i:i+n])
                            digest = hashlib.sha256(term.encode()).hexdigest()
                            self.assertNotIn(digest,blocked,f'{path.name}:{line_number}')


if __name__=='__main__':
    unittest.main()
