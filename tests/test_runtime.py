import io, json, os, subprocess, tarfile, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import runtime as r


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.deb = next(Path('.').glob('*.deb'))
        self.sig = json.loads(Path('config/latest.json').read_text())['platforms']['linux-x86_64-deb']['signature']

    def test_signature(self):
        r.verify(self.deb, self.sig, r.SEED)
        bad = self.root/'bad'
        bad.write_bytes(b'bad')
        with self.assertRaises(subprocess.CalledProcessError):
            r.verify(bad, self.sig, r.SEED)
        with self.assertRaises(ValueError):
            r.verify(self.deb, self.sig, '5.0.0')

    def test_archive(self):
        bad = self.root/'archive'
        with patch.object(tarfile, 'open', return_value=unittest.mock.MagicMock()) as archive:
            archive.return_value.__enter__.return_value = [tarfile.TarInfo('../escape')]
            with self.assertRaisesRegex(ValueError,'unsafe archive'):
                r.unpack(self.deb, bad)

    def test_offline(self):
        with patch.dict(os.environ,TRIGGERS_AUTO_UPDATE='0'), patch.object(r,'fetch') as fetch:
            self.assertEqual(r.update(self.root,self.root,self.root), self.root)
            fetch.assert_not_called()

    def test_recovery(self):
        with patch.dict(os.environ, HOME=str(self.root)), patch.object(r,'check'), patch.object(r,'update') as update, patch.object(r,'launch') as launch:
            root = self.root/'.local/share/triggers-runtime'
            new = root/'versions/5.0.0'
            new.mkdir(parents=True)
            update.return_value = new
            launch.side_effect = [(1,1),(0,20)]
            self.assertEqual(r.main(),0)
            self.assertEqual((root/'current').readlink().name,r.SEED)
            update.side_effect = TimeoutError('offline')
            launch.side_effect = [(0,20)]
            self.assertEqual(r.main(),0)
            self.assertEqual((root/'current').readlink().name,r.SEED)

    def test_install(self):
        stage = self.root/'stage'
        stage.mkdir()
        (self.root/'versions').mkdir()
        def download(url, output, kind, limit):
            r.shutil.copyfile('config/latest.json' if kind == 'UPDATE' else self.deb,output)
        with patch.object(r,'fetch',download), patch.object(r,'check'):
            installed = r.update(self.root, Path('4.10.1'),stage)
            self.assertTrue((installed/r.BIN).is_file())
            self.assertTrue((installed/r.PLUGIN).is_file())

    def test_child_lifecycle(self):
        exe = self.root/r.BIN
        exe.parent.mkdir(parents=True)
        exe.write_text('#!/bin/sh\nsleep 0.3 &\nexit 0\n')
        exe.chmod(0o755)
        import ctypes
        ctypes.CDLL(None).prctl(36,1,0,0,0)
        status,elapsed = r.launch(self.root)
        self.assertEqual(status,0)
        self.assertGreaterEqual(elapsed,0.29)
