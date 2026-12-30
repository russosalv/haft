#!/usr/bin/env python3
"""Native candidate checks; all mutable CLI state lives in disposable repositories."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

if not __debug__:
    raise SystemExit("Python optimization disables required safety assertions; run without -O/PYTHONOPTIMIZE")

ASSETS = ('haft-linux-amd64.tar.gz', 'haft-linux-arm64.tar.gz', 'haft-darwin-arm64.tar.gz')
VERSION = '9.1.1-nonoise.2'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checksum(directory, asset):
    rows = (directory / 'checksums.txt').read_text().splitlines()
    matches = [r for r in rows if r.split() and r.split()[-1].lstrip('*') == asset]
    assert len(matches) == 1, (asset, matches)
    assert re.fullmatch(r'[0-9a-f]{64} [ *]' + re.escape(asset), matches[0]), matches
    assert digest(directory / asset) == matches[0][:64], asset


def extract(archive, target, sidecar_only=False):
    with tarfile.open(archive, 'r:gz') as tar:
        members = tar.getmembers()
        for m in members:
            assert not m.name.startswith('/') and '..' not in Path(m.name).parts
            assert m.isfile() or m.isdir(), ('unsupported archive member', m.name)
        selected = [m for m in members if m.name == 'runtimes' or m.name.startswith('runtimes/')] if sidecar_only else members
        assert selected
        tar.extractall(target, members=selected, filter='data')
    assert os.access(target / 'runtimes/haft-embed/bin/haft-embed', os.X_OK)


def smoke(binary, prior, sha):
    spec = importlib.util.spec_from_file_location('supersession', Path(__file__).with_name('test-decision-supersession.py'))
    fixture = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixture)
    assert re.fullmatch('[0-9a-f]{40}', sha)
    assert binary.is_absolute() and prior.is_absolute()
    with tempfile.TemporaryDirectory(prefix='haft-candidate-') as tmp:
        base = Path(tmp).resolve()
        env = {'PATH': '/usr/bin:/bin', 'HOME': str(base / 'home'),
               'XDG_CONFIG_HOME': str(base / 'config'), 'XDG_CACHE_HOME': str(base / 'cache'),
               'XDG_DATA_HOME': str(base / 'data'), 'TMPDIR': str(base),
               'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'}
        Path(env['HOME']).mkdir()
        def run(exe, repo, *args):
            p = subprocess.run([str(exe), *args], cwd=repo, env=env, text=True,
                               capture_output=True, timeout=120)
            assert p.returncode == 0, p.stdout + p.stderr
            return p.stdout
        assert run(binary, base, '--version').strip() == 'haft ' + VERSION
        detail = run(binary, base, 'version')
        assert 'commit:  ' + sha[:8] in detail, detail
        assert '9.1.1-nonoise.1' in run(prior, base, '--version')
        def skills(repo):
            for host in ('.claude', '.agents'):
                path = repo / host / 'skills/h-decide/SKILL.md'
                text = path.read_text()
                section = text.split('## Replacing an existing decision\n', 1)[1]
                assert section.index('create it once') < section.index('haft decision supersede')
                assert 'If recovery is ambiguous' in section
                verify = (repo / host / 'skills/h-verify/SKILL.md').read_text()
                assert 'haft_refresh(action="supersede"' not in verify
                replacement = verify.split('## Replacement after verification\n', 1)[1]
                for marker in ('create the replacement first', 'Never retry',
                               'terminal or otherwise noncurrent', 'operator_confirmation_required'):
                    assert marker in replacement, (host, marker)
        for upgrade in (False, True):
            repo = base / ('upgrade' if upgrade else 'fresh')
            repo.mkdir()
            subprocess.run(['git', 'init', '--quiet', str(repo)], env=env, check=True)
            run(prior if upgrade else binary, repo, 'init', '--local', '--claude', '--codex')
            if upgrade:
                payload = {'mode': 'tactical', 'problem_statement': 'Disposable upgrade fixture',
                           'selected_title': 'Preserved old decision', 'why_selected': 'Synthetic regression',
                           '_skips': ['selection_policy', 'counterargument', 'weakest_link', 'why_not_others',
                                      'rollback', 'predictions', 'invariants', 'affected_files'],
                           '_skip_reason': 'Disposable synthetic fixture'}
                inp = base / 'old.json'
                inp.write_text(json.dumps(payload))
                record = json.loads(run(prior, repo, 'artifact', 'create', 'decision.decide', '--input-file', str(inp), '--json'))
                old = record['id']
                initial = fixture.read_decision(prior, repo, env, old)
                assert initial['status'] in ('active', 'refresh_due'), initial
                assert 'Preserved old decision' in json.dumps(initial), initial
                assert 'Disposable upgrade fixture' in json.dumps(initial), initial
                records = repo / '.haft/decisions'
                before = {p.name: p.read_bytes() for p in records.glob('*.md')}
                assert len(before) == 1 and any(record['id'] in n for n in before)
                run(binary, repo, 'init', '--local', '--claude', '--codex')
                assert fixture.read_decision(binary, repo, env, old) == initial
                assert {p.name: p.read_bytes() for p in records.glob('*.md')} == before
            skills(repo)
    # Reuse the exact existing parser and full create/failure/link/retry fixture.
    # This module instance is candidate-only; the released fixture's pinned default is unchanged.
    fixture.static_checks()
    fixture.fixture(binary, expected_sha256=digest(binary))
    print('PASS native candidate', sha, VERSION, digest(binary))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['sidecar', 'package', 'smoke', 'manifest'])
    p.add_argument('--directory', type=Path, required=True)
    p.add_argument('--asset', choices=ASSETS)
    p.add_argument('--sha')
    p.add_argument('--prior', type=Path)
    a = p.parse_args()
    d = a.directory.resolve()
    if a.mode == 'sidecar':
        checksum(d, a.asset)
        extract(d / a.asset, d / 'prior')
        extract(d / a.asset, Path.cwd(), sidecar_only=True)
    elif a.mode == 'package':
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp).resolve()
            extract(d / a.asset, target)
            assert {x.name for x in target.iterdir()} == {'haft', 'runtimes', 'README.md', 'LICENSE', 'CHANGELOG.md'}
            assert os.access(target / 'haft', os.X_OK)
            smoke(target / 'haft', a.prior.resolve(), a.sha)
        (d / 'checksums.txt').write_text(digest(d / a.asset) + '  ' + a.asset + '\n')
        checksum(d, a.asset)
    elif a.mode == 'manifest':
        assert re.fullmatch('[0-9a-f]{40}', a.sha)
        assert sorted(x.name for x in d.glob('*.tar.gz')) == sorted(ASSETS)
        rows = []
        for asset in ASSETS:
            part = d / (asset + '.sha256')
            assert part.read_text() == digest(d / asset) + '  ' + asset + '\n'
            rows.append(part.read_text())
        (d / 'checksums.txt').write_text(''.join(rows))
        for asset in ASSETS:
            checksum(d, asset)
        (d / 'source.json').write_text(json.dumps({'source_sha': a.sha, 'version': VERSION,
            'prior_release': 'v9.1.1-nonoise.1', 'purpose': 'build-only candidate; no release'}, indent=2) + '\n')
    else:
        smoke(d / 'haft', a.prior.resolve(), a.sha)

if __name__ == '__main__':
    main()
