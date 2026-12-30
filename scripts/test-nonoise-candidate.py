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
from unittest import mock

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

    def test_smoke_scripts_reject_optimization(self):
        for name in ('smoke-nonoise-candidate.py', 'test-decision-supersession.py'):
            for flag in ('-O', '-OO'):
                p = subprocess.run([sys.executable, flag, str(Path(__file__).with_name(name))],
                                   capture_output=True, text=True)
                self.assertNotEqual(p.returncode, 0)
                self.assertIn('optimization disables required safety assertions', p.stderr)

    def test_released_fixture_keeps_fixed_pin(self):
        spec = importlib.util.spec_from_file_location('fixture', Path(__file__).with_name('test-decision-supersession.py'))
        fixture = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fixture)
        pin = '80223b4f3601c8ed5f6617ace2ab6360b207c96eab4ef8052089138fa6950638'
        self.assertEqual(fixture.PIN, pin)
        self.assertEqual(fixture.fixture.__kwdefaults__['expected_sha256'], pin)

    def test_shared_query_handles_buffered_notifications_and_partial_lines(self):
        spec = importlib.util.spec_from_file_location('fixture', Path(__file__).with_name('test-decision-supersession.py'))
        fixture = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fixture)
        # A local fake stdio peer sends a notification and partial response in
        # one write: bytes already read must survive the next selector cycle.
        peer = """
import json, os, sys
for line in sys.stdin.buffer:
    request = json.loads(line)
    if 'id' not in request:
        continue
    result = {} if request['method'] == 'initialize' else {'content': [{'type': 'text', 'text': 'exact fixture result'}]}
    response = json.dumps({'jsonrpc': '2.0', 'id': request['id'], 'result': result}).encode() + b'\\n'
    os.write(1, b'{"jsonrpc":"2.0","method":"notifications/message"}\\n' + response[:7])
    os.write(1, response[7:])
"""
        popen = subprocess.Popen
        def start_peer(*args, **kwargs):
            return popen([sys.executable, '-c', peer], **kwargs)
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(fixture.subprocess, 'Popen', side_effect=start_peer):
                self.assertEqual(fixture.query(Path('/unused'), Path(tmp), {},
                                               {'action': 'related', 'artifact_ref': 'dec-fixture'}),
                                 'exact fixture result')

    def test_workflow_boundaries(self):
        text = (Path(__file__).resolve().parents[1] / '.github/workflows/nonoise-candidate.yml').read_text()
        for forbidden in ('workflow_dispatch', 'contents: write', 'secrets.', 'github.token',
                          'GH_TOKEN', 'gh release', '--recursive', 'submodules: true'):
            self.assertNotIn(forbidden, text)
        self.assertLess(text.index('go test ./internal/cli'), text.index('- name: Build native candidate'))
        self.assertEqual(text.count('uses: actions/setup-python@v6'), 2)
        self.assertEqual(text.count("python-version: '3.12'"), 2)
        self.assertIn('COPYFILE_DISABLE=1 tar czf', text)
        self.assertLess(text.index('go test ./internal/artifact'), text.index('- name: Build native candidate'))
        self.assertIn("-run '^TestMaintenanceJudgmentReplacementRecommendations$'", text)
        for required in ('-count=1', 'Test(DecisionSupersessionRouting', 'ArtifactCreateCLI',
                         'DispatchToolRejectsMCPBinding', 'branches: [ci/nonoise2-release-candidate]', 'contents: read',
                         'ubuntu-latest', 'ubuntu-24.04-arm', 'macos-latest',
                         'git submodule update --init -- data/FPF', 'CGO_ENABLED:',
                         'ref: ${{ github.sha }}', 'persist-credentials: false'):
            self.assertIn(required, text)


if __name__ == '__main__':
    unittest.main()
