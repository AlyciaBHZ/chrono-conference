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
from unittest.mock import MagicMock, call, patch
from urllib.parse import parse_qs, urlsplit

import numpy as np

import common
import pipeline
import venue
from camera import verify as camera_checks
from camera.verify import motion_spikes, scene_delta
from redesign import prepare_m03_assets, render as redesign_render
from sound import books_gain, insert, voice_envelope

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'edit'))
try:
    import edit as picture
    from build_feature import mix_chapters
    import verify_master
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
    def test_deep_lobby_uses_both_named_variants_with_selected_takes(self):
        with patch.object(camera_checks, 'verify') as inspect:
            camera_checks.main(['0', '10', '--deep-lobby'])
        self.assertCountEqual([call.args for call in inspect.call_args_list], [
            (0, None), (10, None),
            (1, 'm03_screen1_lobby_nyxid_soul'), (2, 'm04_screen1_lobby_heca_fleet'),
        ])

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

    def test_metrics_fall_back_per_key(self):
        with TemporaryDirectory() as temp:
            live, override = (Path(temp)/name for name in ('live.json', 'override.json'))
            live.write_text('{"books":{"labs":160}}')
            override.write_text('{"books":{"labs":157,"films":85}}')
            with patch.dict(os.environ, CINEMA_LIVE_STATS=str(live), CINEMA_METRICS=str(override)):
                self.assertEqual(common.metric('books', 'labs'), 160)
                self.assertEqual(common.metric('books', 'films'), 85)
                self.assertEqual(common.metric('books', 'scripted_figures'), 241)
                self.assertEqual(common.metric('books', 'unmeasured', 0), 0)
                live.unlink()
                self.assertEqual(common.metric('books', 'labs'), 157)


class PipelineTests(unittest.TestCase):
    def test_cli_commands_and_defaults(self):
        parser = pipeline.parser()
        for name in ('doctor','deep-assets','decks','camera','capture-live','sound-patch','edit',
                     'catalog','voice','verify-site','build','clean'):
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
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch.object(pipeline.subprocess,'run') as cli, \
                patch.object(pipeline,'urlopen') as network, patch.object(pipeline,'chrome_path') as chrome, \
                patch.object(pipeline,'font_path') as fonts, patch.object(pipeline,'voice_runtime') as voice:
            status = pipeline.main(['doctor','--dry-run'])
        self.assertEqual(status,0)
        self.assertIn('would check ffmpeg',out.getvalue())
        self.assertIn('WebGL 2',out.getvalue())
        self.assertIn('would check voice runtime',out.getvalue())
        self.assertIn('would check https://chrono-metaverse-chronoai.apps.nyxid.ai/s/street-corner',
                      out.getvalue().splitlines())
        self.assertNotIn('#' + 'share' + '=', out.getvalue() + err.getvalue())
        for mock in (cli,network,chrome,fonts,voice):
            mock.assert_not_called()

    def test_voice_runtime_requires_both_files_and_runs_one_import_probe(self):
        with TemporaryDirectory() as temp, patch.object(pipeline, 'REPO', Path(temp)), \
                patch.object(pipeline, 'voice_python', return_value='voice-python'), \
                patch.object(pipeline.subprocess, 'run') as cli:
            models = Path(temp)/'.cache/film/models'
            models.mkdir(parents=True)
            (models/'sample.onnx').write_bytes(b'model')
            (models/'sample.bin').touch()
            with self.assertRaisesRegex(FileNotFoundError, r'\*\.bin'):
                pipeline.voice_runtime({})
            cli.assert_not_called()
            (models/'sample.bin').write_bytes(b'voices')
            self.assertEqual(pipeline.voice_runtime({}), 'packages import and model files present')
        cli.assert_called_once()
        command = cli.call_args.args[0]
        self.assertEqual(command[:2], ['voice-python', '-c'])
        self.assertEqual(command[-1], str(Path(temp)/'theme/film/requirements.txt'))
        self.assertTrue(cli.call_args.kwargs['check'])

    def test_voice_imports_resolve_distribution_names_and_namespaces(self):
        files = {
            'sample-package': ['sample_package/__init__.py', 'docs/__init__.py'],
            'sample-lib': ['shared/nested/__init__.py', 'shared/nested/more/__init__.py'],
            'standalone': ['standalone.py'],
        }
        distributions = {name: SimpleNamespace(files=list(map(Path, paths))) for name, paths in files.items()}
        with TemporaryDirectory() as temp, patch.object(pipeline.metadata, 'distribution',
                side_effect=distributions.__getitem__), patch.object(pipeline, 'import_module') as load:
            requirements = Path(temp)/'requirements.txt'
            requirements.write_text('# pinned inputs\n\nsample-package==1\nsample-lib==2\nstandalone==3 # pin\n')
            pipeline.check_voice_imports(requirements)
        self.assertEqual(load.call_args_list, [call('sample_package'), call('shared.nested'), call('standalone')])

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

    def test_catalog_counts_published_sources_and_registered_media(self):
        output = io.StringIO()
        with redirect_stdout(output), patch.object(pipeline.subprocess, 'run') as cli:
            self.assertEqual(pipeline.main(['catalog', '--json']), 0)
        cli.assert_not_called()
        report = json.loads(output.getvalue())
        self.assertEqual(report['camera_input'],
                         'Checked-in read-only online venue share (tools/project/cinema/specs/venue.json)')
        self.assertEqual(report['video_count'], 37)
        self.assertEqual({film['id'] for film in report['book_films']}, {
            'never-hand-a-key', 'next-friday', 'the-second-reply', 'six-ai-employees', 'build-for-what-comes-next',
            'from-flower-to-seat', 'virtual-launch-2026', 'ratchet-of-logic',
        })
        self.assertEqual([film['id'] for film in report['hidden_book_films']], ['golden-deficit'])
        for film in report['book_films']:
            self.assertEqual(film['command'], f"./tbook build films --book {film['book']} --film {film['id']}")
            self.assertEqual(film['status'], 'reproducible_in_repo')
        self.assertEqual({row['title'] for row in report['cinema_masters']}, {
            'Feature 1080p', 'Feature 720p', 'Teaser 1080p', 'Teaser 720p',
            *(f'M{i:02d}' for i in range(1,11)),
        })
        self.assertTrue(all(row['status'] == 'reproducible_in_repo' and row['command'].endswith('pipeline.py build')
                            for row in report['cinema_masters']))
        self.assertEqual({Path(file).name.split('_')[0] for file in report['archival_clips']},
                         {'c02', 'c04', 'c05', 'p1', 'ui05'})
        self.assertEqual(len(report['scores']), 2)
        chapter, = report['redesign_chapters']
        self.assertEqual(chapter['id'], 'M03')
        self.assertEqual(chapter['status'], 'program_in_repo_missing_external_stills')
        self.assertTrue((common.REPO/chapter['renderer']).is_file())
        self.assertEqual(len(set(chapter['external_stills'])), 19)
        self.assertTrue({'before.png', 'after.png'}.issubset(chapter['external_stills']))
        finance = report['prebuilt_asset_videos']
        self.assertEqual([Path(row['file']).name.split('_')[0] for row in finance],
                         [f'fin{i:02d}' for i in range(9)])
        self.assertEqual({row['status'] for row in finance}, {'prebuilt_binary_missing_generator'})
        self.assertEqual(len(report['archival_clips']) + len(finance), len(list((HERE/'assets').glob('*.mp4'))))

    def test_redesign_forwards_options_and_defaults(self):
        with TemporaryDirectory() as temp, patch.object(pipeline.subprocess, 'run') as cli:
            work = Path(temp).resolve()
            self.assertEqual(pipeline.main(['redesign', '--work-dir', str(work)]), 0)
            self.assertEqual(pipeline.main(['redesign', '--chapters', 'M03', '--out-root', str(work/'out'),
                                            '--model-dir', str(work/'models'), '--skip-audio',
                                            '--preview-frames', '0,17', '--no-gpu']), 0)
        default, explicit = [item.args[0] for item in cli.call_args_list]
        command = [sys.executable, HERE/'redesign/render.py', '--chapters', 'M03']
        self.assertEqual(default, [*command, '--out-root', str(work/'redesign'),
                                   '--model-dir', str(common.REPO/'.cache/film/models')])
        self.assertEqual(explicit, [*command, '--out-root', str(work/'out'), '--model-dir', str(work/'models'),
                                    '--skip-audio', '--preview-frames', '0,17', '--no-gpu'])

    def test_default_camera_installs_three_once_and_keeps_address_in_environment(self):
        address = common.read_json(HERE/'specs/venue.json')['viewer_url']
        with TemporaryDirectory() as temp, patch.dict(os.environ, clear=True):
            work = Path(temp).resolve()
            three = work/'three-runtime/node_modules/three/build/three.module.js'
            def execute(cmd, **kwargs):
                self.assertTrue(kwargs['check'])
                if cmd[0] == 'npm':
                    three.parent.mkdir(parents=True)
                    three.touch()
            with patch.object(pipeline.subprocess, 'run', side_effect=execute) as cli, \
                    patch.object(pipeline, 'chrome_path', return_value=None), \
                    patch.object(pipeline, 'media'), patch.object(pipeline, 'require', side_effect=lambda path: path), \
                    patch('venue.build_metaverse') as local:
                args = ['camera', '--work-dir', temp, '--ids', '0', '--deep-lobby']
                self.assertEqual(pipeline.main(args), 0)
                self.assertEqual(pipeline.main([*args, '--scout']), 0)
            local.assert_not_called()
        install, capture, validation, scout = cli.call_args_list
        self.assertEqual(install.args[0], ['npm', 'install', '--prefix', work/'three-runtime',
                                          '--no-save', '--no-audit', '--no-fund', 'three@0.184.0'])
        self.assertNotIn('CINEMA_VIEWER_URL', install.kwargs['env'])
        for recording in (capture, scout):
            self.assertEqual(recording.args[0][:2], ['node', HERE/'camera/session.mjs'])
            self.assertTrue(all(address not in str(arg) for arg in recording.args[0]))
            self.assertTrue(recording.kwargs['env']['CINEMA_VIEWER'] == address)
            self.assertEqual(recording.kwargs['env']['CINEMA_THREE'], str(three.parent))
        self.assertEqual(validation.args[0], [sys.executable, HERE/'camera/verify.py', '0', '--deep-lobby'])

    def test_camera_viewer_url_environment_and_cli_override_default(self):
        env_url = 'https://example.org/s/environment'
        cli_url = 'https://example.org/s/explicit'
        with patch.dict(os.environ, {'CINEMA_VIEWER_URL': env_url}, clear=True), \
                patch.object(pipeline.subprocess, 'run') as cli, \
                patch.object(pipeline, 'chrome_path', return_value=None), \
                patch.object(pipeline, 'media'), patch.object(pipeline, 'require'), \
                patch('venue.build_metaverse') as local:
            args = ['camera', '--ids', '3', '--scout', '--three-dir', 'three']
            self.assertEqual(pipeline.main(args), 0)
            self.assertEqual(pipeline.main([*args, '--viewer-url', cli_url, '--scene-seq', '4']), 0)
        local.assert_not_called()
        for recording, address in zip(cli.call_args_list, (env_url, cli_url), strict=True):
            self.assertEqual(recording.args[0], ['node', HERE/'camera/session.mjs', 'ids=3&scout'])
            self.assertEqual(recording.kwargs['env']['CINEMA_VIEWER'], address)

    def test_camera_local_venue_and_legacy_selectors_use_sdk(self):
        default_share = common.read_json(HERE/'specs/venue.json')['viewer_url']
        explicit_share = 'https://example.org/s/explicit'
        address = 'http://127.0.0.1:1234/s/scene'
        for options, share, seq in (
            (['--local-venue', '--viewer-url', address], default_share, None),
            (['--share-url', explicit_share], explicit_share, None),
            (['--scene-seq', '4'], default_share, 4),
        ):
            with self.subTest(options=options), TemporaryDirectory() as temp, \
                    patch.dict(os.environ, clear=True), \
                    patch.object(pipeline.subprocess, 'run') as cli, \
                    patch.object(pipeline, 'chrome_path', return_value=None), \
                    patch.object(pipeline, 'media'), patch.object(pipeline, 'require'), \
                    patch('venue.build_metaverse') as local, patch('venue.viewer') as viewer:
                work = Path(temp).resolve()
                sdk, web, scene = work/'cli.js', work/'web', work/'scene'
                local.return_value = sdk, web, scene
                viewer.return_value.__enter__.return_value = address
                self.assertEqual(pipeline.main(['camera', '--work-dir', temp, '--ids', '3', '--scout', *options]), 0)
                env = local.call_args.args[2]
                local.assert_called_once_with(work/'metaverse', 'dev', env)
                viewer.assert_called_once()
                self.assertEqual(viewer.call_args.args, (sdk, web, scene, env))
                self.assertTrue(viewer.call_args.kwargs['share_url'] == share)
                self.assertEqual(viewer.call_args.kwargs['scene_seq'], seq)
                cli.assert_called_once_with(['node', HERE/'camera/session.mjs', 'ids=3&scout'],
                                            cwd=common.REPO, env={**env, 'CINEMA_VIEWER': address}, check=True)

    def test_voice_runs_with_its_interpreter_and_score_overrides(self):
        with TemporaryDirectory() as temp, patch.object(pipeline, 'voice_python', return_value='/env/python'), \
                patch.object(pipeline.subprocess, 'run') as cli:
            self.assertEqual(pipeline.main(['voice', '--work-dir', temp, '--score', 'score.mp3',
                                            '--trailer-score', 'teaser.mp3']), 0)
        self.assertEqual(cli.call_args.args[0], [
            '/env/python', HERE/'audio_voice.py', '--model-dir', str(common.REPO/'.cache/film/models'),
            '--output', str(Path(temp).resolve()/'seed'), '--score', str(Path('score.mp3').resolve()),
            '--trailer-score', str(Path('teaser.mp3').resolve()),
        ])

    def test_voice_selects_film_runtime_only_when_dependencies_are_missing(self):
        cached = pipeline.REPO/'.cache/film/venv/bin/python'
        with patch.object(Path, 'is_file', return_value=True):
            with patch.object(common.importlib.metadata, 'version', return_value='1'):
                self.assertEqual(pipeline.voice_python(), sys.executable)
            with patch.object(common.importlib.metadata, 'version',
                              side_effect=common.importlib.metadata.PackageNotFoundError):
                self.assertEqual(pipeline.voice_python(), str(cached))

    def test_verify_runs_master_and_manifest_caption_checks(self):
        feature = {'feature': {key: {'file': value} for key, value in pipeline.FEATURE_MASTERS.items()}}
        with patch.object(pipeline, 'read_json', return_value=feature), \
                patch.object(pipeline.subprocess, 'run') as cli:
            self.assertEqual(pipeline.main(['verify','frozen-edit','--out-dir','qa','--ocr-bin','reader']), 0)
            self.assertEqual(pipeline.main(['verify','frozen-edit','--skip-captions']), 0)
        master, captions, master_only = [call.args[0] for call in cli.call_args_list]
        self.assertEqual(master[1], HERE/'edit/verify_master.py')
        self.assertEqual(master[-2:], ['--ocr-bin', str(Path('reader').resolve())])
        self.assertEqual(captions[1:4], [HERE/'edit/captions.py', '--manifest',
                                        str(Path('frozen-edit/feature-manifest.json').resolve())])
        self.assertEqual(captions[-2:], [str(Path('frozen-edit', file).resolve())
                                         for file in pipeline.FEATURE_MASTERS.values()])
        self.assertEqual(master_only[1], master[1])

    def test_verify_site_passes_token_variable_name_and_local_output(self):
        with patch.object(pipeline, 'chrome_path', return_value=None), patch.object(pipeline.subprocess, 'run') as cli:
            self.assertEqual(pipeline.main(['verify-site','--url','http://localhost:8000/cinema/',
                                            '--out-dir','qa','--github-token-env','RELEASE_TOKEN']), 0)
        self.assertEqual(cli.call_args.args[0], [
            'node', HERE/'verify_site.mjs', '--url', 'http://localhost:8000/cinema/',
            '--out-dir', str(Path('qa').resolve()), '--github-token-env', 'RELEASE_TOKEN',
        ])

    def test_build_runs_all_stages_in_order_and_mounts_verified_cut(self):
        with TemporaryDirectory() as temp:
            work = Path(temp).resolve()
            frozen = work/'frozen-test'
            calls = []
            with patch.object(pipeline, 'chrome_path', return_value=None), \
                    patch.object(pipeline, 'capture_live', side_effect=lambda *a: calls.append('live')), \
                    patch.object(pipeline, 'run_script', side_effect=lambda name,*a: calls.append(name)), \
                    patch.object(pipeline, 'camera', side_effect=lambda *a: calls.append('camera')) as camera, \
                    patch.object(pipeline, 'voice', side_effect=lambda *a: calls.append('voice') or work/'seed'), \
                    patch.object(pipeline, 'edit', side_effect=lambda *a,**kw: calls.append('edit') or frozen), \
                    patch.object(pipeline, 'verify', side_effect=lambda *a: calls.append('verify')) as verify, \
                    patch.object(pipeline, 'mount_local', side_effect=lambda *a: calls.append('mount')):
                self.assertEqual(pipeline.main(['build','--work-dir',temp,'--mount-local']), 0)
            self.assertTrue(camera.call_args.args[0].deep_lobby)
            self.assertEqual(verify.call_args.args[0].frozen_dir, frozen)
        self.assertEqual(calls, ['live','deep_assets/render.py','decks/decks.py','camera','voice',
                                 'edit','verify','mount'])

    def test_clean_checks_tracked_paths_and_never_follows_mount_symlinks(self):
        with TemporaryDirectory() as temp:
            repo = Path(temp).resolve()
            work = repo/'.cache/shoot'
            archive = work/'frozen-archive'
            site = repo/'_site/cinema/media'
            out = repo/'books/volume/films/film/out'
            for directory in (archive, work/'camera', site, out):
                directory.mkdir(parents=True)
            (out.parent/'film.json').touch()
            (archive/'source.mp4').touch()
            (site/'link.mp4').symlink_to(archive/'source.mp4')
            (site/'regular.mp4').touch()
            tracked = b'.cache/shoot/frozen-archive/source.mp4\0books/volume/films/film/out/keep.mp4\0'
            with patch.object(pipeline, 'REPO', repo), redirect_stdout(io.StringIO()), \
                    patch.object(pipeline.subprocess, 'check_output', return_value=tracked) as git:
                options = ['clean','--work-dir',str(work),'--book-out','--site-media']
                self.assertEqual(pipeline.main([*options,'--dry-run']), 0)
                self.assertTrue((work/'camera').exists() and (site/'link.mp4').is_symlink())
                self.assertEqual(pipeline.main(options), 0)
                git.assert_called_with(['git', 'ls-files', '-z'], cwd=repo)
            self.assertFalse((work/'camera').exists() or (site/'link.mp4').is_symlink())
            self.assertTrue((archive/'source.mp4').is_file() and out.is_dir() and (site/'regular.mp4').is_file())


class VenueTests(unittest.TestCase):
    def test_sdk_previews_a_share_in_a_matching_temporary_workspace(self):
        share = 'https://example.org/s/shared-scene#' + 'share=example'
        address = 'http://127.0.0.1:1234/s/shared-scene'
        with TemporaryDirectory() as temp:
            root = Path(temp)
            sdk, web, scene = root/'cli.js', root/'web', root/'original-scene'
            scene.mkdir()
            config = scene/'metaverse.json'
            config.write_text('{"spaceId": "original-scene"}', encoding='utf-8')
            with patch.object(venue.subprocess, 'run') as cli, patch.object(venue, 'serve') as serve:
                serve.return_value.__enter__.return_value = address
                with venue.viewer(sdk, web, scene, {}, share_url=share, scene_seq=4) as viewer_url:
                    self.assertEqual(viewer_url, address)
                    workspace = serve.call_args.args[2]
                    self.assertEqual(workspace.parent, root)
                    self.assertNotEqual(workspace, scene)
                    self.assertTrue((workspace/'build/main.ts').is_file())
                self.assertFalse(workspace.exists())
                self.assertEqual(common.read_json(config), {'spaceId': 'original-scene'})
            self.assertEqual(cli.call_args_list, [
                call(['node', sdk, 'init', 'shared-scene', workspace], cwd=workspace, env={}, check=True),
                call(['node', sdk, 'pull', '--assets', '--share', share, '--seq', '4'],
                     cwd=workspace, env={}, check=True),
                call(['node', sdk, 'build'], cwd=workspace, env={}, check=True),
            ])


class RedesignTests(unittest.TestCase):
    def test_render_selects_shared_voice_python_and_bundled_cdp(self):
        with TemporaryDirectory() as temp, patch.object(redesign_render, 'WORK', Path(temp)), \
                patch.object(redesign_render, 'prepare_render_inputs') as prepare, \
                patch.object(redesign_render, 'voice_python', return_value='/env/python'), \
                patch.object(redesign_render, 'render_chapter', return_value=Path('preview.png')) as chapter, \
                patch.object(redesign_render.subprocess, 'run') as cli, redirect_stdout(io.StringIO()):
            out = Path(temp)/'redesign'
            self.assertEqual(redesign_render.main(['--preview-frames', '0,2', '--no-gpu']), 0)
            prepare.assert_called_once_with(out)
            chapter.assert_called_once_with('M03', out, HERE/'redesign/render_cdp.mjs',
                                            gpu=False, preview_frames='0,2')
            self.assertEqual(cli.call_args.args[0], [
                '/env/python', str(HERE/'redesign/build_audio.py'), '--spec', str(HERE/'redesign/cues_spec.json'),
                '--model-dir', str(common.REPO/'.cache/film/models'), '--score',
                str(common.REPO/'books/launch-keynote/films/virtual-launch-2026/music/score.mp3'),
                '--out-root', str(out), '--chapters', 'M03',
            ])

    def test_render_preview_uses_exact_frames_and_deploys_scene_module(self):
        with TemporaryDirectory() as temp, patch.object(redesign_render, 'chrome_path', return_value=None), \
                patch.object(redesign_render.subprocess, 'run') as cli:
            out = Path(temp)
            chapter = out/'m03'
            chapter.mkdir()
            (chapter/'timeline.json').write_text('{"total_frames": 6}')
            sheet = redesign_render.render_chapter('M03', out, gpu=False, preview_frames='0,2,4')
            self.assertEqual(sheet, chapter/'preview_sample.png')
            self.assertEqual(cli.call_args.args[0], [
                'node', str(HERE/'redesign/render_cdp.mjs'), '--html', str(chapter/'scene.html'),
                '--timeline', str(chapter/'timeline.json'), '--settle-rafs', '1',
                '--frames', '0,2,4', '--contact-sheet', str(sheet), '--contact-cols', '3',
            ])
            self.assertTrue(cli.call_args.kwargs['check'])
            self.assertEqual((chapter/'motion-kit.mjs').read_bytes(), (HERE/'redesign/motion-kit.mjs').read_bytes())
            self.assertEqual((chapter/'timeline_data.js').read_text(), 'window.__TIMELINE__ = {"total_frames": 6};\n')

    def test_prepare_copies_six_bundled_svgs_offline(self):
        with TemporaryDirectory() as temp, patch.object(prepare_m03_assets, 'urlopen') as fetch, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(prepare_m03_assets.main(['--assets-root', temp, '--brand-only']), 0)
            names = prepare_m03_assets.OFFICIAL_SVGS
            self.assertEqual(len(names), 6)
            self.assertEqual({p.name: p.read_bytes() for p in (Path(temp)/'brand').iterdir()},
                             {name: (HERE/'redesign/brand'/name).read_bytes() for name in names})
        fetch.assert_not_called()

    def test_prepare_downloads_missing_verbatim_svgs_with_timeout(self):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0"/></svg>\n'
        response = MagicMock()
        response.__enter__.return_value.read.return_value = svg
        with TemporaryDirectory() as temp, patch.object(prepare_m03_assets, 'urlopen', return_value=response) as fetch, \
                redirect_stdout(io.StringIO()):
            out = Path(temp)
            with patch.object(prepare_m03_assets, 'HERE', out/'no-bundled-brand'):
                self.assertEqual(prepare_m03_assets.main(['--assets-root', temp, '--brand-only']), 0)
            names = prepare_m03_assets.OFFICIAL_SVGS
            self.assertEqual(len(names), 6)
            self.assertEqual(fetch.call_args_list, [
                call(f'https://raw.githubusercontent.com/ChronoAIProject/NyxID/main/frontend/public/{name}',
                     timeout=20) for name in names
            ])
            self.assertEqual({p.name: p.read_bytes() for p in (out/'brand').iterdir()},
                             {name: svg for name in names})
            self.assertFalse((out/'stills_clean').exists())

    def test_prepare_rejects_invalid_download_and_lists_missing_stills(self):
        response = MagicMock()
        with TemporaryDirectory() as temp, patch.object(prepare_m03_assets, 'urlopen', return_value=response) as fetch, \
                patch.object(prepare_m03_assets, 'HERE', Path(temp)/'no-bundled-brand'):
            output = io.StringIO()
            with redirect_stderr(output), self.assertRaises(SystemExit) as error:
                prepare_m03_assets.main(['--assets-root', temp])
            self.assertEqual(error.exception.code, 2)
            self.assertIn('--stills-dirs', output.getvalue())
            for name in prepare_m03_assets.STAGING_PNGS:
                self.assertIn(name, output.getvalue())
            fetch.assert_not_called()
            for data in (b'', b'<html/>'):
                response.__enter__.return_value.read.return_value = data
                with self.assertRaisesRegex(ValueError, 'expected a non-empty SVG'):
                    prepare_m03_assets.main(['--assets-root', temp, '--brand-only'])
                self.assertFalse((Path(temp)/'brand').exists())


class MasterTests(unittest.TestCase):
    def test_checksums_reject_unlisted_video(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            (path/'feature.mp4').write_bytes(b'media')
            (path/'SHA256SUMS').write_text(hashlib.sha256(b'media').hexdigest()+'  feature.mp4\n')
            self.assertEqual(verify_master.checksums(path, {'feature.mp4'}), 1)
            with self.assertRaisesRegex(ValueError, 'Missing SHA256SUMS'):
                verify_master.checksums(path, {'feature.mp4', 'teaser.mp4'})

    def test_mp4_faststart_requires_metadata_before_media(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/'movie.mp4'
            path.write_bytes(b'\0\0\0\x08moov\0\0\0\x08mdat')
            self.assertTrue(verify_master.faststart(path))
            path.write_bytes(b'\0\0\0\x08mdat\0\0\0\x08moov')
            self.assertFalse(verify_master.faststart(path))
            path.write_bytes(b'\0\0\0\x20moov')
            self.assertFalse(verify_master.faststart(path))


class SoundTests(unittest.TestCase):
    def test_release_cues_keep_bilingual_counts_and_native_speed(self):
        modular = common.read_json(common.SPECS/'modular-timings.json')['modules']
        books = common.read_json(common.SPECS/'m09-timeline.json')
        teaser = common.read_json(common.SPECS/'trailer-edit.json')
        rows = {cue['id']: cue for group in [books, *modular[:-1], teaser] for cue in group['cues']}
        revisions = {'M07-08': ('24,537',), 'M09-07': ('1,315', '2,533'),
                     'M09-08': ('155', '823'), 'M09-10': ('84', '241'),
                     'T11b': ('155', '84', '1,300')}
        for key, counts in revisions.items():
            with self.subTest(cue=key):
                row = rows[key]
                self.assertTrue(all(value in row[language] for value in counts for language in ('en', 'zh')))
                self.assertEqual(row['narration_en'], row['tts_input'])
                self.assertEqual(row.get('effective_speed_factor', row.get('speed')), 1)
                self.assertIn('13 hundred' if key == 'T11b' else counts[0], row['tts_input'])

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
    def test_default_venue_spec_contains_one_read_only_share_url(self):
        spec = common.read_json(HERE/'specs/venue.json')
        self.assertIsInstance(spec, dict)
        self.assertEqual(set(spec), {'viewer_url'})
        address = spec['viewer_url']
        self.assertIsInstance(address, str)
        prefix = 'https://chrono-metaverse-chronoai.apps.nyxid.ai/s/street-corner#' + 'share='
        self.assertTrue(address.startswith(prefix))
        tokens = parse_qs(urlsplit(address).fragment).get('share', [])
        self.assertTrue(len(tokens) == 1 and tokens[0].strip())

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
                if path != HERE/'specs/venue.json':
                    self.assertNotIn('#' + 'share' + '=', source)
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
