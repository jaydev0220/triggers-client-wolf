import base64, fcntl, json, os, re, shutil, subprocess, sys, tarfile, tempfile
from pathlib import Path

SEED = '4.10.2'
ROOT = 'https://github.com/SAOFR-DEV/Triggers-Client-Releases/releases'
KEY = base64.b64decode('RWTMHib7mXL9Ec6GCR9QEGWsGHARbZrHNJ0l+YdMrGBism4L9TkzZkJj')
BIN = 'usr/bin/triggers-client'
PLUGIN = 'usr/lib/Triggers Client/gstreamer-1.0/libgsttauriasset.so'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version(value):
    require(re.fullmatch(r'(0|[1-9]\d{0,5})(\.(0|[1-9]\d{0,5})){2}', value), 'invalid stable version')
    return tuple(map(int, value.split('.')))


def verify(deb, signature, v):
    _, raw, comment, global_sig = base64.b64decode(signature, validate=True).splitlines()
    packet = base64.b64decode(raw, validate=True)
    require(packet[:10] == b"ED" + KEY[2:10] and len(packet) == 74, 'wrong signing key')
    require(comment.startswith(b'trusted comment: ') and comment.endswith(
        f'file:Triggers Client_{v}_amd64.deb\tversion:{v}'.encode()), 'wrong release')
    with tempfile.TemporaryDirectory() as temp:
        key = Path(temp)/'key'
        key.write_bytes(bytes.fromhex('302a300506032b6570032100') + KEY[10:])
        signed = Path(temp)/'comment'
        signed.write_bytes(packet[10:] + comment[17:])
        import hashlib
        digest = Path(temp)/"digest"
        digest.write_bytes(hashlib.blake2b(deb.read_bytes()).digest())
        for data, sig in [(digest, packet[10:]), (signed, base64.b64decode(global_sig))]:
            path = Path(temp)/'sig'
            path.write_bytes(sig)
            subprocess.run(['openssl','pkeyutl','-verify','-rawin','-pubin','-keyform','DER',
                            '-inkey',key,'-sigfile',path,'-in',data], check=True)


def unpack(deb, dest):
    with deb.open('rb') as stream:
        require(stream.read(8) == b'!<arch>\n', 'bad deb')
        for expected in ('debian-binary','control.tar.gz','data.tar.gz'):
            header = stream.read(60)
            require(header[:16].strip().rstrip(b'/').decode() == expected, 'unexpected member')
            size = int(header[48:58])
            if expected != 'data.tar.gz':
                stream.seek(size + size%2, 1)
        with tarfile.open(fileobj=stream, mode='r|gz') as archive:
            total = 0
            for item in archive:
                name = Path(item.name)
                total += item.size
                require(total <= 256*1024**2 and not name.is_absolute() and '..' not in name.parts
                        and (item.isdir() or item.isfile()), 'unsafe archive')
                if item.isfile() and str(name) in (BIN, PLUGIN):
                    target = dest/name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as out:
                        shutil.copyfileobj(archive.extractfile(item), out)
                    target.chmod(0o555)
    for name in (BIN, PLUGIN):
        with (dest/name).open('rb') as f:
            h = f.read(20)
            require(h[:6] == b'\x7fELF\x02\x01' and h[18:] == b'>\0', 'wrong ELF')


def fetch(url, output, kind, limit):
    timeout = int(os.getenv('TRIGGERS_'+kind+'_TIMEOUT', '15' if kind == 'UPDATE' else '120'))
    require(0 < timeout <= 3600, 'invalid timeout')
    subprocess.run(['curl','--proto','=https','-fsSL','--max-time',str(timeout),
                    '--max-filesize',str(limit),'-o',output,url], check=True, timeout=timeout+2)


def check(folder):
    subprocess.run(['bash','/opt/triggers/dependencies.sh',folder], check=True)


def update(root, old, stage):
    if os.getenv('TRIGGERS_AUTO_UPDATE','1') != '1':
        return old
    require(os.getenv('TRIGGERS_UPDATE_CHANNEL','stable') == 'stable', 'unsupported channel')
    pin = os.getenv('TRIGGERS_VERSION','')
    if pin:
        version(pin)
        if (root/'versions'/pin).is_dir():
            return root/'versions'/pin
    release = 'download/v'+pin if pin else 'latest/download'
    meta = stage/'latest.json'
    fetch(f'{ROOT}/{release}/latest.json', meta, 'UPDATE', 1024**2)
    info = json.loads(meta.read_text())
    v = info['version']
    if pin:
        require(v == pin, 'pin mismatch')
    elif version(v) <= version(old.name):
        return old
    target = root/'versions'/v
    if target.is_dir():
        return target
    asset = info['platforms']['linux-x86_64-deb']
    url = f'{ROOT}/download/v{v}/Triggers.Client_{v}_amd64.deb'
    require(asset['url'] == url, 'unexpected URL')
    deb = stage/'client.deb'
    fetch(url, deb, 'DOWNLOAD', 128*1024**2)
    verify(deb, asset['signature'], v)
    unpack(deb, stage/v)
    check(stage/v)
    (stage/v).rename(target)
    return target


def switch(root, folder):
    link = root/'.next'
    link.unlink(missing_ok=True)
    link.symlink_to('versions/'+folder.name)
    link.replace(root/'current')


def launch(folder):
    import signal, time
    env = dict(os.environ, GST_PLUGIN_PATH=str((folder/PLUGIN).parent))
    start = time.monotonic()
    proc = subprocess.Popen([folder/BIN], env=env, start_new_session=True)
    def stop(*_):
        global stopping
        stopping = True
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    signal.signal(signal.SIGTERM, stop)
    status = proc.wait()
    while True:
        try:
            os.wait()
        except ChildProcessError:
            break
    return status, time.monotonic()-start


stopping = False


def main():
    import ctypes
    require(os.getuid() != 0, 'non-root required')
    require(ctypes.CDLL(None).prctl(36,1,0,0,0) == 0, 'subreaper unavailable')
    root = Path.home()/'.local/share/triggers-runtime'
    versions = root/'versions'
    versions.mkdir(parents=True, exist_ok=True)
    lock = (root/'lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    stage = root/'staging'
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir()
    seed = versions/SEED
    if not seed.is_symlink() and not seed.exists():
        seed.symlink_to('/opt/seed')
    current = root/'current'
    old = root/current.readlink() if current.is_symlink() else seed
    if old.parent != versions or not old.is_dir():
        old = seed
    try:
        check(old)
    except subprocess.CalledProcessError:
        old = seed
    try:
        candidate = update(root,old,stage)
        check(candidate)
    except Exception as error:
        print('Update failed:',error,file=sys.stderr)
        candidate = old
    finally:
        shutil.rmtree(stage)
    for folder in dict.fromkeys((candidate,old,seed)):
        switch(root,folder)
        if os.getenv('TRIGGERS_LOG_LEVEL','info') != 'error':
            print('Launching',folder.name,flush=True)
        try:
            status, elapsed = launch(folder)
        except OSError:
            status, elapsed = 1,0
        if stopping or not status or elapsed >= 15:
            break
        print("Startup failed:", folder.name, file=sys.stderr)
    keep = max(2,int(os.getenv('TRIGGERS_KEEP_VERSIONS','2')))
    ordered = sorted(versions.iterdir(),key=lambda p:p.lstat().st_mtime,reverse=True)
    for path in list(dict.fromkeys([folder,old,*(p for p in ordered if not p.is_symlink())]))[keep:]:
        if path.is_dir() and not path.is_symlink() and re.fullmatch(r'\d+\.\d+\.\d+',path.name):
            shutil.rmtree(path)
    return status


if __name__ == '__main__':
    sys.exit(main())
