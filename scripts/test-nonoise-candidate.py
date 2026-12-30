#!/usr/bin/env python3
"""Offline tests of candidate packaging validation; does not execute Haft."""
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('candidate', Path(__file__).with_name('smoke-nonoise-candidate.py'))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


class CandidateTests(unittest.TestCase):
    def test_checksum_rejects_missing_duplicate_wrong_digest_and_malformed(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            asset = c.ASSETS[0]
            (d / asset).write_bytes(b'synthetic archive')
            good = c.digest(d / asset) + '  ' + asset + '\n'
            for bad in ('', good + good, '0' * 64 + '  ' + asset + '\n', good.replace('  ', ' ')):
                (d / 'checksums.txt').write_text(bad)
                with self.assertRaises(AssertionError):
                    c.checksum(d, asset)
            (d / 'checksums.txt').write_text(good)
            c.checksum(d, asset)

    def test_manifest_exact_assets_and_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            sha = 'a' * 40
            def manifest(ok=True):
                p = subprocess.run([sys.executable, str(Path(c.__file__)), 'manifest',
                                    '--directory', str(d), '--sha', sha], capture_output=True)
                self.assertEqual(p.returncode == 0, ok, p.stderr)
            manifest(False)
            for asset in c.ASSETS:
                (d / asset).write_bytes(asset.encode())
                (d / (asset + '.sha256')).write_text(c.digest(d / asset) + '  ' + asset + '\n')
            manifest()
            self.assertEqual(len((d / 'checksums.txt').read_text().splitlines()), 3)
            self.assertIn(sha, (d / 'source.json').read_text())
            (d / 'haft-extra.tar.gz').write_bytes(b'extra')
            manifest(False)
            (d / 'haft-extra.tar.gz').unlink()
            (d / c.ASSETS[0]).write_bytes(b'tampered')
            manifest(False)

    def test_sidecar_extraction_does_not_copy_prior_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            archive = d / 'fixture.tar.gz'
            with tarfile.open(archive, 'w:gz') as tar:
                for name in ('haft', 'runtimes/haft-embed/bin/haft-embed'):
                    info = tarfile.TarInfo(name)
                    info.mode = 0o755
                    info.size = 1
                    tar.addfile(info, io.BytesIO(b'x'))
            c.extract(archive, d / 'sidecar', sidecar_only=True)
            self.assertFalse((d / 'sidecar/haft').exists())
            c.extract(archive, d / 'baseline')
            self.assertTrue((d / 'baseline/haft').is_file())

    def test_extraction_rejects_traversal_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, link in (('../escape', False), ('runtimes/link', True)):
                archive = d / 'fixture.tar.gz'
                with tarfile.open(archive, 'w:gz') as tar:
                    info = tarfile.TarInfo(name)
                    if link:
                        info.type = tarfile.SYMTYPE
                        info.linkname = '/tmp/escape'
                        tar.addfile(info)
                    else:
                        info.size = 1
                        tar.addfile(info, io.BytesIO(b'x'))
                with self.assertRaises(AssertionError):
                    c.extract(archive, d / 'extracted')

    def test_workflow_boundaries(self):
        text = (Path(__file__).resolve().parents[1] / '.github/workflows/nonoise-candidate.yml').read_text()
        for forbidden in ('workflow_dispatch', 'contents: write', 'secrets.', 'github.token',
                          'GH_TOKEN', 'gh release', '--recursive', 'submodules: true'):
            self.assertNotIn(forbidden, text)
        for required in ('branches: [ci/nonoise2-release-candidate]', 'contents: read',
                         'ubuntu-latest', 'ubuntu-24.04-arm', 'macos-latest',
                         'git submodule update --init -- data/FPF', 'CGO_ENABLED:',
                         'ref: ${{ github.sha }}', 'persist-credentials: false'):
            self.assertIn(required, text)


if __name__ == '__main__':
    unittest.main()
