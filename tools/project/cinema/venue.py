"""Build and serve the selected metaverse revision through its scene SDK."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import queue
import re
import subprocess
from tempfile import TemporaryDirectory
import threading
from urllib.parse import unquote, urlsplit

from common import METAVERSE, read_json, safe_ref


def build_metaverse(folder, ref, env):
    ref = safe_ref(ref)
    new = not folder.exists()
    if new:
        subprocess.run(['git','clone',METAVERSE,folder],check=True)
    run = lambda *args: subprocess.check_output(['git','-C',folder,*args],text=True).strip()
    if run('remote','get-url','origin') != METAVERSE:
        raise ValueError(f'Unexpected metaverse origin in {folder}')
    if run('status','--porcelain','--untracked-files=no'):
        raise ValueError(f'Metaverse checkout has tracked edits in {folder}')
    subprocess.run(['git','-C',folder,'fetch','--no-tags','origin',ref],check=True)
    revision = run('rev-parse','FETCH_HEAD^{commit}')
    subprocess.run(['git','-C',folder,'checkout','--detach',revision],check=True)
    print('Metaverse revision',revision,flush=True)
    sdk = folder/'sdk/typescript'
    web = folder/'web'
    scene = folder/'scenes/marina-bay'
    for project in (sdk,web):
        subprocess.run(['npm','ci'],cwd=project,env=env,check=True)
        subprocess.run(['npm','run','build'],cwd=project,env=env,check=True)
    return sdk/'dist/cli.js',web,scene


@contextmanager
def viewer(sdk, web, scene, env, share_url=None, scene_seq=None):
    with ExitStack() as stack:
        if share_url:
            space_id = unquote(urlsplit(share_url).path.rstrip('/').rsplit('/',1)[-1])
            if space_id != read_json(scene/'metaverse.json')['spaceId']:
                # The SDK requires a matching space ID. Keep foreign snapshots out of the checkout.
                scene = Path(stack.enter_context(TemporaryDirectory(prefix='cinema-venue-',dir=scene.parent)))
                script = scene/'build/main.ts'
                script.parent.mkdir()
                script.write_text('export default () => ({ ops: [] });\n',encoding='utf-8')
                subprocess.run(['node',sdk,'init',space_id,scene],cwd=scene,env=env,check=True)
        if share_url or scene_seq is not None or not (scene/'space.json').is_file():
            pull = ['node',sdk,'pull','--assets']
            if share_url:
                pull += ['--share',share_url]
            if scene_seq is not None:
                pull += ['--seq',str(scene_seq)]
            try:
                subprocess.run(pull,cwd=scene,env=env,check=True)
            except subprocess.CalledProcessError as error:
                raise RuntimeError(f'Metaverse scene pull exited {error.returncode}') from None
        subprocess.run(['node',sdk,'build'],cwd=scene,env=env,check=True)
        yield stack.enter_context(serve(sdk,web,scene,env))


@contextmanager
def serve(sdk, web, scene, env):
    cmd = ['node',sdk,'dev','--no-watch','--host','127.0.0.1','--port','0',
           '--web-dist',web/'dist']
    with subprocess.Popen(cmd,cwd=scene,env=env,stdout=subprocess.PIPE,text=True) as child:
        messages = queue.Queue()

        def consume():
            seen_url = False
            for line in child.stdout:
                print(line.rstrip(),flush=True)
                match = re.search(r'http://127\.0\.0\.1:\d+/s/[^\s]+',line)
                if match and not seen_url:
                    messages.put(match.group())
                    seen_url = True
            if not seen_url:
                messages.put(None)

        reader = threading.Thread(target=consume)
        reader.start()
        try:
            try:
                address = messages.get(timeout=300)
            except queue.Empty as error:
                raise RuntimeError('Metaverse preview emitted no listening address') from error
            if not address:
                raise RuntimeError(f'Metaverse preview exited before listening (status {child.wait()})')
            yield address
        finally:
            if child.poll() is None:
                child.terminate()
            try:
                child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
            reader.join()
