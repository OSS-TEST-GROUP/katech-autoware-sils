#!/usr/bin/env python3
"""Install, prepare fixed inputs, and run the 100-photo functional scenario."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from evaluate import clone_sources, verify_sources, save, sha, now

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'inputs.lock.json'

def clean_env():
    env = dict(os.environ)
    for name in ('PYTHONPATH', 'PYTHONHOME'):
        env.pop(name, None)
    return env

def call(args, **kwargs):
    subprocess.run([str(x) for x in args], check=True, env=clean_env(), **kwargs)

def virtual_python(work):
    path = work / 'venv/bin/python'
    if not path.is_file():
        raise ValueError('Run setup first: no evaluation Python environment')
    return path

def setup(work):
    if sys.version_info[:2] != (3, 10):
        raise ValueError('Use Python 3.10 (tested Ubuntu 22.04 amd64). Example: python3.10 run.py setup ...')
    if shutil.which('git') is None:
        raise ValueError('Install git and python3-venv first; see README.md')
    work.mkdir(parents=True, exist_ok=True)
    if not (work / 'venv').exists():
        call([sys.executable, '-m', 'venv', work / 'venv'])
    python = virtual_python(work)
    call([python, '-m', 'pip', 'install', '--no-cache-dir', '-r', HERE / 'requirements.txt'])
    if not (work / 'repos').exists():
        clone_sources(work / 'repos')
    sources = verify_sources(work / 'repos')
    package = work / 'repos/universe/perception/autoware_korean_traffic_light_models'
    code = ('import sys;sys.path.insert(0,sys.argv[1]);'
            'from autoware_korean_traffic_light_models.model_io import main;'
            'sys.argv=[sys.argv[0],"download","--directory",sys.argv[2]];main()')
    call([python, '-c', code, package, work / 'models'])
    with (work / 'installed-packages.txt').open('w') as out:
        call([python, '-m', 'pip', 'freeze'], stdout=out)
    save(work / 'setup.json', {'finished': now(), 'sources': sources,
         'requirements_sha256': sha(HERE/'requirements.txt'), 'inputs_lock_sha256': sha(MANIFEST),
         'python': sys.version, 'scope': 'setup only; not a functional result'})
    print('Setup complete. Prepare inputs next.')

def valid_source_bytes(raw, case):
    return len(raw) == case['archive_member']['size'] and hashlib.sha256(raw).hexdigest() == case['sha256']

def prepare_inputs(work, source_dir=None, data_root=None):
    fixture = json.loads(MANIFEST.read_text())
    target = work / 'fixtures'
    if target.exists():
        verify_inputs(work)
        print('Existing frozen inputs verified. No replacement performed.')
        return
    work.mkdir(parents=True, exist_ok=True)
    archives = {}
    if data_root:
        if not data_root.is_dir(): raise ValueError('AIHub dataset directory does not exist')
        wanted = {c['archive_member']['tar_basename'] for c in fixture['cases']}
        for path in data_root.rglob('*.tar'):
            if path.name in wanted: archives.setdefault(path.name, []).append(path)
        missing = wanted - archives.keys()
        if missing: raise ValueError('Required uncompressed TAR archives missing: '+', '.join(sorted(missing)))
    with tempfile.TemporaryDirectory(prefix='.fixtures-', dir=work) as tmp:
        stage = Path(tmp)
        for c in fixture['cases']:
            if Path(c['file']).name != c['file']: raise ValueError('Unsafe fixture filename')
            if source_dir:
                source = source_dir / c['file']
                raw = source.read_bytes()
                if not valid_source_bytes(raw, c): raise ValueError('Image size/checksum mismatch: '+c['id'])
            else:
                member = c['archive_member']; raw = None
                for archive in archives[member['tar_basename']]:
                    with archive.open('rb') as stream:
                        stream.seek(member['offset']); candidate = stream.read(member['size'])
                    if valid_source_bytes(candidate, c): raw = candidate; break
                if raw is None: raise ValueError('No matching archived image for '+c['id']+'; obtain the frozen input bundle or matching AIHub archive version')
            (stage / c['file']).write_bytes(raw)
        shutil.copyfile(MANIFEST, stage / 'fixtures.json')
        # Publish only complete, verified inputs; never modify source photos.
        stage.rename(target)
    verify_inputs(work)
    print('100 fixed input images ready.')

def verify_inputs(work):
    path = work / 'fixtures/fixtures.json'
    if not path.is_file() or sha(path) != sha(MANIFEST):
        raise ValueError('Missing/changed fixed manifest. Run inputs; do not edit labels or boxes.')
    cases = json.loads(path.read_text())['cases']
    for case in cases:
        file = path.parent / case['file']
        if file.is_symlink() or not file.is_file() or sha(file) != case['sha256']:
            raise ValueError('Missing/changed image: '+case['id'])
    return len(cases)

def run(work, output):
    python = virtual_python(work)
    verify_sources(work / 'repos'); verify_inputs(work)
    call([python, HERE/'repeat_five.py', '--repos', work/'repos', '--models', work/'models',
          '--fixtures', work/'fixtures/fixtures.json', '--output', output])
    print('Completed. See '+str(output/'summary.json'))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    for name in ('setup','inputs','verify','run'):
        command = sub.add_parser(name); command.add_argument('--work-dir', type=Path, required=True)
        if name == 'inputs':
            choice = command.add_mutually_exclusive_group(required=True)
            choice.add_argument('--fixtures-dir', type=Path)
            choice.add_argument('--data-root', type=Path)
        if name == 'run': command.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); work = a.work_dir.resolve()
    try:
        if a.action == 'setup': setup(work)
        elif a.action == 'inputs': prepare_inputs(work, a.fixtures_dir, a.data_root)
        elif a.action == 'verify':
            print(json.dumps({'sources':verify_sources(work/'repos'),'verified_images':verify_inputs(work)}))
        else: run(work, a.output.resolve())
        return 0
    except (OSError,ValueError,subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
        print('ERROR: '+str(exc), file=sys.stderr)
        return 2

if __name__ == '__main__': raise SystemExit(main())
