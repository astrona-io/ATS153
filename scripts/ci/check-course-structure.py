#!/usr/bin/env python3
"""Check registration, module order and the exam-ready lab layout."""
from pathlib import Path
import importlib.util
import json
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parents[2]
SHARED = Path(__file__).resolve().parent / 'lab-files'
# Files every lab carries unchanged; the key is the path inside the lab.
SHARED_FILES = {
    'testing/check.py': 'check.py',
    'testing/verify-start.sh': 'verify-start.sh',
    'testing/wait-solved.sh': 'wait-solved.sh',
    'bootstrap/helpers.sh': 'vm-helpers.sh',
}
# Every lab is a qemu lab. It runs its scripts inside its VM through the
# generated vm/ wrappers (scripts/ci/vm-lab.py), so config.yaml names those.
VM_LIFECYCLE = ['vm/verify-start.sh', 'vm/apply-solution.sh', 'vm/wait-solved.sh']
spec = importlib.util.spec_from_file_location('vm_lab', Path(__file__).with_name('vm-lab.py'))
vm_lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vm_lab)
MAX_MINUTES = 20
DESTROY = '<!-- astrona:playground:destroy -->'
COURSE = '153'
LAB_MARKER = '/etc/astrona-lab'


def lab_suffix(name):
    match = re.fullmatch(rf'ats-{COURSE}-lab-(\d{{3}})-(\d{{2}})-(\d{{2}})', name)
    if not match:
        raise ValueError(f'{name}: lab name must be ats-{COURSE}-lab-<section>-<module>-<lab>')
    return f'{COURSE}-' + '-'.join(match.groups())


def check_sources(config, cfg):
    blocks = [(stage, cfg.get(stage) or {}) for stage in ('bootstrap', 'testing', 'teardown', 'validation')]
    for vm in cfg['runtime'].get('qemu') or []:
        blocks += [(stage, vm.get(stage) or {}) for stage in ('bootstrap', 'validation')]
    for stage, block in blocks:
        items = block.get('init', []) + block.get('scripts', [])
        if block.get('script'):
            items.append(block['script'])
        for item in items:
            if item.get('type') in ('file', 'folder') and not (config.parent / item['source']).exists():
                raise ValueError(f'{config}: missing {stage} source {item["source"]}')


def check_lab(root, lab, entry):
    directory = root / lab
    cfg = yaml.safe_load((directory / 'config.yaml').read_text())
    name = cfg['metadata']['name']
    suffix = lab_suffix(name)
    if cfg['runtime']['type'] != 'qemu':
        raise ValueError(f'{lab}: a Linux lab runs in a qemu VM')
    init = [item.get('source') for item in cfg.get('testing', {}).get('init', [])]
    if init != VM_LIFECYCLE:
        raise ValueError(f'{lab}: testing.init must be {VM_LIFECYCLE}')
    # A multi-VM lab keeps its lab files, bootstrap and graders on one VM.
    block = vm_lab.lab_block(cfg)
    if block is not cfg and (cfg.get('bootstrap') or cfg.get('validation')):
        raise ValueError(f'{lab}: a multi-VM lab has no root bootstrap or validation')
    scripts = (block.get('validation') or {}).get('scripts', [])
    if not scripts or block['validation'].get('script'):
        raise ValueError(f'{lab}: validation needs one scripts entry per outcome')
    wrapper = (SHARED / 'validate-outcome.sh').read_bytes()
    for grader in scripts:
        if not grader.get('description') or not isinstance(grader.get('points'), int):
            raise ValueError(f'{lab}: grader {grader.get("name")} needs a description and points')
        source = f'vm/validate-{grader["name"]}.sh'
        if grader['source'] != source:
            raise ValueError(f'{lab}: grader {grader["name"]} must use {source}')
        if (directory / f'validation/validate-{grader["name"]}.sh').read_bytes() != wrapper:
            raise ValueError(f'{lab}: validation/validate-{grader["name"]}.sh differs from scripts/ci/lab-files/validate-outcome.sh')
    listed = {f'validation/validate-{grader["name"]}.sh' for grader in scripts}
    present = {str(path.relative_to(directory)) for path in directory.glob('validation/*')}
    if listed != present:
        raise ValueError(f'{lab}: validation/ files and config.yaml differ: {sorted(listed ^ present)}')
    for path, shared in SHARED_FILES.items():
        if (directory / path).read_bytes() != (SHARED / shared).read_bytes():
            raise ValueError(f'{lab}: {path} differs from scripts/ci/lab-files/{shared}')
    if [item.get('source') for item in (block.get('bootstrap') or {}).get('init', [])] != ['vm/install.sh']:
        raise ValueError(f'{lab}: bootstrap.init of a qemu lab must be vm/install.sh')
    requirements = json.loads((directory / 'testing/requirements.json').read_text())
    outcomes = {grader['name'] for grader in scripts}
    tagged = {item['outcome'] for item in requirements.get('behavior', []) if 'outcome' in item}
    live = directory / 'testing/live.py'
    if live.exists():
        tagged |= set(re.findall(r"wants\('([\w-]+)'\)", live.read_text()))
    if tagged != outcomes:
        raise ValueError(f'{lab}: graded outcomes and config.yaml differ: {sorted(tagged ^ outcomes)}')
    if (requirements.get('lab'), requirements.get('runtime')) != (name, 'qemu'):
        raise ValueError(f'{lab}: requirements.json needs lab {name} and runtime qemu')
    if not re.fullmatch(r'/home/student/[a-z]+-' + re.escape(suffix), requirements.get('workspace', '')):
        raise ValueError(f'{lab}: workspace must be /home/student/<role>-{suffix}')
    for script in ['validate.sh', 'solution/apply.sh', 'bootstrap/setup.sh']:
        text = (directory / script).read_text()
        if LAB_MARKER not in text or f'"{name}"' not in text:
            raise ValueError(f'{lab}: {script} needs the lab guard')
    minutes = re.fullmatch(r'(\d+)m', str(entry.get('estimated_duration', '')))
    if not minutes or int(minutes.group(1)) > MAX_MINUTES:
        raise ValueError(f'{lab}: astrona.yaml needs estimated_duration Nm with N <= {MAX_MINUTES}')
    if entry.get('difficulty') not in ('beginner', 'intermediate'):
        raise ValueError(f'{lab}: difficulty must be beginner (level 1) or intermediate (level 2)')
    # Last, so a broken source file reports its own rule first.
    if vm_lab.stale(directory):
        raise ValueError(f'{lab}: stale {vm_lab.stale(directory)}; run python3 scripts/ci/vm-lab.py {lab}')
    return name


def module_of(path):
    match = re.match(r'sections/section-\d+/module-\d+/', path)
    return match.group(0) if match else None


def validate(root):
    course = yaml.safe_load((root / 'astrona.yaml').read_text())
    entries = [entry for module in course['modules'] for entry in module.get('content', [])]
    paths = [entry['path'] for entry in entries]
    if len(paths) != len(set(paths)):
        raise ValueError('course content paths must be unique')
    for path in paths:
        if not (root / path).exists():
            raise ValueError(f'missing registered content: {path}')
    labs = {entry['path']: entry for entry in entries if entry['type'] == 'lab'}
    actual = {str(path.parent.relative_to(root)) for path in root.glob('sections/**/labs/lab-*/config.yaml')}
    if set(labs) != actual:
        raise ValueError(f'lab registration mismatch: {sorted(set(labs) ^ actual)}')
    names = set()
    for config in sorted(root.glob('sections/**/config.yaml')):
        cfg = yaml.safe_load(config.read_text())
        name = cfg['metadata']['name']
        if name in names:
            raise ValueError(f'duplicate environment name: {name}')
        names.add(name)
        if cfg['runtime']['type'] != 'qemu':
            raise ValueError(f'{config}: unsupported runtime')
        check_sources(config, cfg)
    # Report every broken lab at once, not only the first.
    errors = []
    for lab, entry in labs.items():
        position = paths.index(lab)
        try:
            if paths[position - 1] != lab + '/question.md':
                raise ValueError(f'{lab}: question.md must immediately precede its lab')
            if position + 1 >= len(paths) or paths[position + 1] != lab + '/solution.md':
                raise ValueError(f'{lab}: solution.md must immediately follow its lab')
            check_lab(root, lab, entry)
        except (ValueError, KeyError, OSError) as error:
            errors.append(str(error))
    if errors:
        raise ValueError('\n  '.join([f'{len(errors)} labs fail:'] + errors))
    # A module's entries are contiguous and its summary is its last reading.
    seen, previous = set(), None
    for entry in entries:
        module = module_of(entry['path'])
        if module and module != previous:
            if module in seen:
                raise ValueError(f'{module}: entries must be contiguous')
            seen.add(module)
        previous = module or previous
    for module in seen:
        own = [entry for entry in entries if module_of(entry['path']) == module and entry['type'] != 'quiz']
        last = own[-1]['path']
        if not re.fullmatch(re.escape(module) + r'course-\d+-summary\.md', last):
            raise ValueError(f'{module}: the summary must be the last entry, found {last}')
        if (root / last).read_text().rstrip().splitlines()[-1] != DESTROY:
            raise ValueError(f'{last}: must end with {DESTROY}')
    return len(labs), len(names) - len(labs)


if __name__ == '__main__':
    try:
        labs, playgrounds = validate(ROOT)
        print(f'PASS: {labs} labs and {playgrounds} playgrounds have valid registration and lifecycle files')
    except (ValueError, KeyError, OSError) as error:
        sys.exit(f'FAIL: {error}')
