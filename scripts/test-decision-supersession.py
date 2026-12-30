#!/usr/bin/env python3
"""Offline released-binary fixture. Never operates on the invoking checkout.

Usage: python3 scripts/test-decision-supersession.py /absolute/path/to/haft
Only the pinned 9.1.1-nonoise.1 executable is accepted; no installation occurs.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import tempfile
import time

if not __debug__:
    raise SystemExit("Python optimization disables required safety assertions; run without -O/PYTHONOPTIMIZE")

PIN = "80223b4f3601c8ed5f6617ace2ab6360b207c96eab4ef8052089138fa6950638"
ROOT = Path(__file__).resolve().parents[1]
CARRIERS = ["internal/cli/skill/h-decide/SKILL.md",
            "packages/haft-pi/skills/h-decide/SKILL.md",
            "packages/haft-pi/prompts/h-decide.md"]


def static_checks():
    sections = []
    for name in CARRIERS:
        text = (ROOT / name).read_text()
        assert 'superseding it first' not in text, name
        section = text.split('## Replacing an existing decision\n', 1)[1].split('\n## ', 1)[0].strip()
        sections.append(section)
        assert section.index('create it once') < section.index('haft decision supersede')
        for marker in ['exact returned', 'leave the old record untouched',
                       'never recreate', 'conflicting terminal', 'read-only',
                       'no execution authority', 'no MCP alias', 'Uncertain output or partial mutation',
                       'If recovery is ambiguous', 'receipt alone is insufficient',
                       'only then correct', 'never match by', 'report partial state']:
            assert marker in section, (name, marker)
    assert len(set(sections)) == 1, 'canonical/Pi route drift'
    verify_sections = []
    for name in ['internal/cli/skill/h-verify/SKILL.md',
                 'packages/haft-pi/skills/h-verify/SKILL.md',
                 'packages/haft-pi/prompts/h-verify.md']:
        text = (ROOT / name).read_text()
        assert 'haft_refresh(action="supersede"' not in text, name
        section = text.split('## Replacement after verification\n', 1)[1].split('\n## ', 1)[0].strip()
        verify_sections.append(section)
        for marker in ['measure', 'terminal or otherwise noncurrent', 'create no new record',
                       'create the replacement first', 'Never retry', 'by recency',
                       'partial state', 'operator_confirmation_required']:
            assert marker in section, (name, marker)
    assert len(set(verify_sections)) == 1, 'canonical/Pi verify route drift'
    print('PASS static canonical/Pi decide and verify routing parity')


# Fixture-local stdio only; callers supply disposable repo and isolated environment.
def query(binary, repo, env, arguments):
    with tempfile.TemporaryFile(mode='w+') as errors:
        server = subprocess.Popen([str(binary), 'serve', '--project-root', str(repo)],
                                  cwd=repo, env=env, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=errors)
        seq = 0
        pending = b''
        def rpc(method, params):
            nonlocal seq, pending
            seq += 1
            server.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': seq,
                                           'method': method, 'params': params}).encode() + b'\n')
            server.stdin.flush()
            deadline = time.monotonic() + 30
            with selectors.DefaultSelector() as sel:
                sel.register(server.stdout, selectors.EVENT_READ)
                while True:
                    while b'\n' not in pending:
                        remaining = deadline - time.monotonic()
                        assert remaining > 0 and sel.select(remaining), 'fixture MCP timeout'
                        chunk = os.read(server.stdout.fileno(), 65536)
                        assert chunk, 'fixture MCP exited'
                        pending += chunk
                    line, pending = pending.split(b'\n', 1)
                    response = json.loads(line)
                    if response.get('id') == seq:
                        assert 'error' not in response, response
                        return response['result']

        try:
            rpc('initialize', {'protocolVersion': '2024-11-05', 'capabilities': {},
                               'clientInfo': {'name': 'isolated-regression', 'version': '1'}})
            server.stdin.write(json.dumps({'jsonrpc': '2.0', 'method': 'notifications/initialized'}).encode() + b'\n')
            server.stdin.flush()
            result = rpc('tools/call', {'name': 'haft_query', 'arguments':
                         arguments})
            assert not result.get('isError'), result
            text = '\n'.join(c['text'] for c in result['content'] if c['type'] == 'text')
            return text
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=10)
            finally:
                server.stdin.close()
                server.stdout.close()


def read_decision(binary, repo, env, ref):
    a = json.loads(query(binary, repo, env, {'action': 'related', 'artifact_ref': ref}))['artifact']
    assert a['id'] == ref and a['kind'] == 'DecisionRecord', a
    return a


def fixture(binary, *, expected_sha256=PIN):
    assert binary.is_absolute() and binary.is_file()
    assert re.fullmatch(r'[0-9a-f]{64}', expected_sha256), 'invalid expected digest'
    assert hashlib.sha256(binary.read_bytes()).hexdigest() == expected_sha256, 'wrong binary'
    with tempfile.TemporaryDirectory(prefix='haft-supersession-') as tmp:
        base = Path(tmp).resolve()
        repo = base / 'repo'
        repo.mkdir()
        # Construct rather than inherit environment: no real home, host config,
        # project-root override, git hooks, or user-level git configuration.
        env = {'PATH': '/usr/bin:/bin', 'HOME': str(base / 'home'),
               'XDG_CONFIG_HOME': str(base / 'config'),
               'XDG_CACHE_HOME': str(base / 'cache'),
               'XDG_DATA_HOME': str(base / 'data'), 'TMPDIR': str(base),
               'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'}
        Path(env['HOME']).mkdir()

        def run(*args, ok=True):
            p = subprocess.run([str(binary), *args], cwd=repo, env=env,
                               text=True, capture_output=True, timeout=60)
            print('CLI', ' '.join(args), 'exit', p.returncode, flush=True)
            if ok:
                assert p.returncode == 0, p.stdout + p.stderr
            else:
                assert p.returncode != 0, p.stdout
            return p

        subprocess.run(['git', 'init', '--quiet', str(repo)], env=env, check=True)
        help_text = run('decision', 'supersede', '--help').stdout
        assert 'There is no MCP alias' in help_text
        run('init', '--help')
        run('serve', '--help')
        run('init', '--core-only')
        contract = json.loads(run('interface', 'decision.decide', '--json').stdout)
        assert contract['current_execution']['cli_command'] == 'haft artifact create decision.decide --input-file input.json --json'

        def create(title, valid=True):
            payload = {'mode': 'tactical', 'problem_statement': 'Isolated supersession regression fixture',
                       'selected_title': title, 'why_selected': 'Explicit operator-authorized fixture choice',
                       '_skips': ['selection_policy', 'counterargument', 'weakest_link', 'why_not_others',
                                  'rollback', 'predictions', 'invariants', 'affected_files'],
                       '_skip_reason': 'Disposable isolated test repository; no product work authorized'}
            if not valid:
                payload['selected_title'] = ''
            path = base / 'input.json'
            path.write_text(json.dumps(payload))
            p = run('artifact', 'create', 'decision.decide', '--input-file', str(path), '--json', ok=valid)
            if valid:
                result = json.loads(p.stdout)
                assert result['kind'] == 'DecisionRecord'
                assert re.fullmatch(r'dec-[A-Za-z0-9-]+', result['id'])
                return result['id']

        def query_local(arguments):
            return query(binary, repo, env, arguments)

        def read(ref):
            return read_decision(binary, repo, env, ref)

        def current(ref):
            a = read(ref)
            assert a['id'] == ref and a['kind'] == 'DecisionRecord'
            assert a['status'] in ['active', 'refresh_due'], a
            return a

        def link(old, new, reason='Explicit isolated replacement', ok=True):
            return run('decision', 'supersede', old, '--new', new, '--reason', reason, '--json', ok=ok)

        old = create('Fixture old')
        initial = current(old)
        create('Invalid fixture replacement', valid=False)
        assert current(old) == initial
        run('decision', 'supersede', old, '--reason', 'Missing successor', '--json', ok=False)
        link('dec-missing-old-fixture', old, ok=False)
        link(old, old, ok=False)
        link(old, 'dec-unknown-fixture', ok=False)
        assert current(old) == initial
        new = create('Fixture replacement')
        current(new)
        link(old, new, reason='', ok=False)
        assert current(old) == initial
        receipt = json.loads(link(old, new).stdout)
        assert receipt['superseded_ref'] == old and receipt['successor_ref'] == new, receipt
        terminal = read(old)
        successor = current(new)
        assert terminal['status'] == 'superseded'
        links = successor.get('links', successor.get('meta', {}).get('links'))
        assert {'ref': old, 'type': 'supersedes'} in links, successor
        # Released CLI may reject repeats. Either outcome must preserve both
        # exact records, versions, and lineage without creating another record.
        repeated = subprocess.run([str(binary), 'decision', 'supersede', old, '--new', new,
                                   '--reason', 'Explicit isolated replacement', '--json'],
                                  cwd=repo, env=env, capture_output=True, text=True, timeout=60)
        print('CLI repeated link exit', repeated.returncode)
        assert read(old) == terminal and current(new) == successor
        link(new, old, ok=False)  # terminal/noncurrent successor
        assert read(old) == terminal and current(new) == successor
        listing = query_local({'action': 'list', 'kind': 'DecisionRecord', 'limit': 100})
        listed_ids = re.findall(r'^[0-9]+\. .*`(dec-[A-Za-z0-9-]+)`', listing, re.MULTILINE)
        assert sorted(listed_ids) == sorted([old, new]), listing
        print('PASS released fixture: exact IDs', old, new, 'terminal/current lineage; rejected requests unchanged')


if __name__ == '__main__':
    static_checks()
    if len(sys.argv) == 2:
        fixture(Path(sys.argv[1]))
    elif len(sys.argv) != 1:
        raise SystemExit(__doc__)
