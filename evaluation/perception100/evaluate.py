#!/usr/bin/env python3
"""Five-run witness evaluator. Never creates a PASS from missing evidence."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / 'targets.lock.json').read_text())

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            h.update(data)
    return h.hexdigest()

def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n')

def checked(cmd, **kwargs):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=600, **kwargs).stdout.strip()

def verify_sources(root):
    evidence = {}
    for name in ('sils', 'autoware', 'universe'):
        folder = root / name
        actual = checked(['git', '-C', str(folder), 'rev-parse', 'HEAD'])
        if actual != LOCK[name]['commit']:
            raise ValueError(name + ': commit mismatch')
        if checked(['git', '-C', str(folder), 'status', '--porcelain', '--untracked-files=no']):
            raise ValueError(name + ': tracked source is modified')
        evidence[name] = actual
    manifest = (root / 'autoware/autoware.repos').read_text()
    if LOCK['universe']['commit'] not in manifest:
        raise ValueError('Top-level source does not pin the selected universe')
    return evidence

def clone_sources(dest):
    dest.mkdir(parents=True, exist_ok=False)
    env = {**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_SYSTEM': '/dev/null',
           'GIT_TERMINAL_PROMPT': '0'}
    # Public HTTPS only. Suppress inherited credentials and configuration overrides.
    for key in list(env):
        if key.startswith('GIT_CONFIG_KEY_') or key.startswith('GIT_CONFIG_VALUE_') or key in (
                'GIT_CONFIG_COUNT', 'GIT_CONFIG_PARAMETERS', 'GIT_ASKPASS', 'SSH_ASKPASS'):
            env.pop(key, None)
    rows = []
    for name in ('sils', 'autoware', 'universe'):
        spec = LOCK[name]; folder = dest / name
        base = ['git', '-c', 'credential.helper=']
        checked(base + ['clone', '--depth', '1', '--filter=blob:none', '--no-checkout',
                        '--single-branch', '--branch', spec['ref'], spec['url'], str(folder)], env=env)
        if name == 'universe':
            checked(base + ['-C', str(folder), 'sparse-checkout', 'set', spec['package']], env=env)
        checked(base + ['-C', str(folder), 'fetch', '--depth', '1', 'origin', spec['commit']], env=env)
        checked(base + ['-C', str(folder), 'checkout', '--detach', spec['commit']], env=env)
        rows.append({'repository': spec['url'], 'commit': spec['commit'], 'anonymous': True, 'time': now()})
        save(dest / 'clone-evidence.json', rows)
    verify_sources(dest)

def sils_verdict(report, drive):
    try:
        trial = report['explicit_bounded_trial']
        return (report['startup_passed'] is True and report['shutdown_passed'] is True
                and not any(report.get(k) for k in ('error', 'cleanup_errors', 'report_copy_error'))
                and trial['passed'] is True and trial['collision_events'] == 0
                and math.isfinite(trial['max_physical_speed_mps'])
                and 0 < trial['max_physical_speed_mps'] <= 2.2
                and drive['passed'] is True and drive['stop_confirmed'] is True
                and drive['distance_completed'] is True and drive['engaged'] is True
                and drive['requested_distance_m'] == 8 and drive['cap_kmh'] == 5
                and math.isfinite(drive['distance_m']) and drive['distance_m'] >= 8
                and not drive.get('error') and not drive.get('stop_error'))
    except (KeyError, TypeError, ValueError):
        return False

def summarize(rows):
    return 'PASS' if len(rows) == 5 and [x['round'] for x in rows] == [1, 2, 3, 4, 5] and all(x['status'] == 'PASS' for x in rows) else 'NOT_PASS'

def run_child(cmd, log, timeout, cleanup=None):
    with log.open('x') as out:
        env = dict(os.environ)
        # Keep model worker independent from an already sourced ROS workspace.
        if not cleanup:
            env.pop('PYTHONPATH', None)
            env.pop('PYTHONHOME', None)
        p = subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT, env=env)
        try:
            return p.wait(timeout=timeout), False
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            # Let SILS perform native STOP and owned-process cleanup first.
            if cleanup:
                try:
                    subprocess.run(cleanup, stdout=out, stderr=subprocess.STDOUT, timeout=30)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            p.send_signal(signal.SIGINT)
            try:
                p.wait(timeout=120)
            except subprocess.TimeoutExpired:
                raise RuntimeError('Supervisor has not stopped; inspect owned session before any further run')
            return p.returncode, True

def run_series(a):
    root = a.repos.resolve(); provenance = verify_sources(root)
    a.out.mkdir(parents=True, exist_ok=False)
    record = {'started': now(), 'mode': 'rehearsal', 'module': a.action, 'sources': provenance,
              'kit_sha256': sha(__file__), 'lock_sha256': sha(HERE / 'targets.lock.json'),
              'python': sys.version, 'platform': platform.platform(), 'rounds': []}
    record['evaluator_files'] = {p.name: sha(p) for p in sorted(HERE.glob('*.py'))}
    # Results are rehearsals until the witness signs the separate record sheet.
    fixture_sha = sha(a.fixtures) if a.action == 'perception' else sha(a.session)
    record['input_manifest_sha256'] = fixture_sha
    used_runs = set()
    for i in range(1, 6):
        directory = a.out / ('round-%02d' % i); directory.mkdir()
        row = {'round': i, 'started': now(), 'status': 'ERROR'}
        try:
            verify_sources(root)
            if a.action == 'perception':
                if sha(a.fixtures) != fixture_sha:
                    raise ValueError('Fixture manifest changed during series')
                cmd = [sys.executable, str(HERE / 'perception_trial.py'), '--repos', str(root),
                       '--models', str(a.models.resolve()), '--fixtures', str(a.fixtures.resolve()),
                       '--output', str(directory / 'result.json')]
                rc, timed_out = run_child(cmd, directory / 'console.txt', 300)
                result = json.loads((directory / 'result.json').read_text()) if (directory / 'result.json').exists() else {}
                passed = result.get('passed') is True
            else:
                if sha(a.session) != fixture_sha:
                    raise ValueError('Session descriptor changed during series')
                cfg = json.loads(a.session.read_text()); bundle = Path(cfg['bundle']).resolve()
                if a.session.resolve() != bundle / 'session.json':
                    raise ValueError('Session path/bundle mismatch')
                marker = bundle / 'last-run.json'
                old = marker.read_bytes() if marker.exists() else None
                session_tool = root / 'sils/tools/session.py'
                cmd = [a.sils_python, str(session_tool), 'run', '--session', str(a.session.resolve()), '--trial', '--seconds', '400']
                cleanup = [a.sils_python, str(session_tool), 'shutdown', '--session', str(a.session.resolve())]
                rc, timed_out = run_child(cmd, directory / 'console.txt', 900, cleanup)
                if not marker.exists() or marker.read_bytes() == old:
                    raise ValueError('No fresh SILS result; previous result cannot be reused')
                latest = json.loads(marker.read_text()); run = Path(latest['run']).resolve()
                if run.parent != bundle / 'runs' or str(run) in used_runs:
                    raise ValueError('Unexpected or repeated runtime evidence path')
                used_runs.add(str(run)); result = json.loads((run / 'result.json').read_text())
                drive = json.loads((run / 'container-reports/bounded-drive.json').read_text())
                save(directory / 'result.json', result); save(directory / 'bounded-drive.json', drive)
                row['runtime_evidence'] = str(run)
                passed = sils_verdict(result, drive)
                if not result.get('shutdown_passed'):
                    raise RuntimeError('SILS cleanup failed; stop series and inspect session')
            row.update(exit_code=rc, timed_out=timed_out, status='PASS' if passed and rc == 0 and not timed_out else 'FAIL')
        except Exception as exc:
            row['error'] = str(exc)
        row['finished'] = now(); record['rounds'].append(row)
        record['status'] = summarize(record['rounds']); save(a.out / 'summary.json', record)
        # Do not auto-retry a broken environment or unsafe cleanup.
        if row['status'] == 'ERROR' or row.get('timed_out'):
            break
    record['finished'] = now(); record['status'] = summarize(record['rounds']); save(a.out / 'summary.json', record)
    with (a.out / 'summary.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['round', 'status', 'started', 'finished', 'error'], extrasaction='ignore')
        writer.writeheader(); writer.writerows(record['rounds'])
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0 if record['status'] == 'PASS' else 1

def preflight(a):
    if bool(a.installation) != bool(a.runtime):
        raise ValueError('Provide both --installation and --runtime for storage checks')
    checks = {'date': now(), 'sources': verify_sources(a.repos.resolve()), 'platform': platform.platform(), 'uid': os.getuid()}
    for name, cmd in [('gpu', ['nvidia-smi', '--query-gpu=name,driver_version,memory.free', '--format=csv,noheader']),
                      ('docker', ['docker', 'info', '--format', '{{.ServerVersion}}'])]:
        try:
            checks[name] = {'ok': True, 'value': checked(cmd)}
        except Exception as exc:
            checks[name] = {'ok': False, 'error': str(exc)}
    checks['note'] = 'Readiness checks only; no functional PASS. Session init also checks assets, image identities, storage and engines.'
    if a.installation and a.runtime:
        # Use the evaluated SILS version's actual mount/free-space guards.
        # A different directory on one disk is supported only with explicit shared mode.
        sys.path.insert(0, str(a.repos.resolve() / 'sils/tools'))
        from session_support import mount_record, storage_health
        try:
            checks['storage'] = {'ok': True, **storage_health(
                a.installation, a.runtime, mount_record(a.installation),
                mount_record(a.runtime), a.storage_layout)}
        except Exception as exc:
            checks['storage'] = {'ok': False, 'layout': a.storage_layout, 'error': str(exc)}
    checks['status'] = 'BLOCKED' if any(not checks[x]['ok'] for x in ('gpu','docker')) or not checks.get('storage', {'ok': True})['ok'] else 'PRECHECK_ONLY'
    save(a.output, checks); print(json.dumps(checks, ensure_ascii=False, indent=2))
    return 1 if checks['status'] == 'BLOCKED' else 0

def main():
    p = argparse.ArgumentParser(description=__doc__); sub = p.add_subparsers(dest='action', required=True)
    c = sub.add_parser('clone'); c.add_argument('--destination', type=Path, required=True)
    q = sub.add_parser('preflight'); q.add_argument('--repos', type=Path, required=True)
    q.add_argument('--output', type=Path, required=True)
    q.add_argument('--installation', type=Path); q.add_argument('--runtime', type=Path)
    q.add_argument('--storage-layout', choices=['independent', 'shared'], default='independent')
    for name in ('perception', 'sils'):
        r = sub.add_parser(name); r.add_argument('--repos', type=Path, required=True); r.add_argument('--out', type=Path, required=True)
        if name == 'perception':
            r.add_argument('--models', type=Path, required=True); r.add_argument('--fixtures', type=Path, required=True)
        else:
            r.add_argument('--session', type=Path, required=True); r.add_argument('--sils-python', default='/usr/bin/python3')
    a = p.parse_args()
    if a.action == 'clone': clone_sources(a.destination); return 0
    if a.action == 'preflight': return preflight(a)
    return run_series(a)

if __name__ == '__main__':
    raise SystemExit(main())
