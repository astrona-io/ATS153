#!/usr/bin/env python3
"""Grade a Linux lab: bounded command checks and live.py.

Run with no argument to grade the whole lab, or with an outcome id to grade
one outcome. Each `behavior` entry in requirements.json and each
`if wants(...)` block in live.py belongs to one outcome; an entry without an
outcome is a guard and runs for every outcome. config.yaml lists one
validation script per outcome (validation/validate-<id>.sh), each with its
points. The file prints one `PASS:` or `FAIL:` line.

The lab runs in its own QEMU virtual machine. astrona runs this file inside
the VM as the VM administrator user, and the learner works as the `student`
user. Every run first checks that this VM is the lab's own: vm/install.sh
writes the lab name to /etc/astrona-lab, and it must equal "lab" in
requirements.json. Commands that must see the learner's own settings run as
`student` with `sudo -u student -H`, in the lab workspace (requirements.json
"workspace", a folder in /home/student).
"""
import json
from pathlib import Path
import subprocess
import sys

DIRECTORY = Path(__file__).resolve().parent
REQUIREMENTS = json.loads((DIRECTORY / 'requirements.json').read_text())
LAB = REQUIREMENTS['lab']
WORKSPACE = REQUIREMENTS['workspace']
STUDENT = 'student'
MARKER = Path('/etc/astrona-lab')
SELECTED = sys.argv[1] if len(sys.argv) > 1 else None
MATCHED = set()


def wants(outcome):
    """True when this outcome is being graded (or the whole lab is)."""
    if SELECTED is None or SELECTED == outcome:
        MATCHED.add(outcome)
        return True
    return False


def selected(check):
    outcome = check.get('outcome')
    return outcome is None or wants(outcome)


def command(args, *, success=True, cwd=None, timeout=20):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, cwd=cwd,
                            stdin=subprocess.DEVNULL)
    if success:
        assert result.returncode == 0, 'Required command failed: ' + ' '.join(args[:4])
    return result


def as_student(*args, success=True):
    """Run a command as the student user, with student's HOME."""
    return command(['sudo', '-u', STUDENT, '-H', *args], success=success)


def student_shell(script, *, interactive=False, success=False):
    """Run a bash command line as student in the workspace. With
    interactive=True, bash reads ~/.bashrc first, as a new terminal does."""
    flags = '-ic' if interactive else '-c'
    return as_student('bash', flags, 'cd ' + WORKSPACE + ' 2>/dev/null; ' + script, success=success)


def exists(path):
    return command(['sudo', 'test', '-e', str(path)], success=False).returncode == 0


def is_directory(path):
    return command(['sudo', 'test', '-d', str(path)], success=False).returncode == 0


def is_symlink(path):
    return command(['sudo', 'test', '-L', str(path)], success=False).returncode == 0


def read(path):
    """The text of a file in the VM; fails the check when it is missing."""
    result = command(['sudo', 'cat', str(path)], success=False)
    assert result.returncode == 0, 'Missing file ' + str(path)
    return result.stdout


def stat(path, field):
    """One `stat --format` field of a path, for example %a (mode), %U
    (owner), %G (group) or %i (inode); fails the check when it is missing."""
    result = command(['sudo', 'stat', '--format', field, str(path)], success=False)
    assert result.returncode == 0, 'Missing ' + str(path)
    return result.stdout.strip()


def answer(name):
    """The text of one answer file in the workspace, without surrounding space."""
    path = WORKSPACE + '/' + name
    assert exists(path), 'Missing ' + path
    return read(path).strip()


def require_workspace():
    assert is_directory(WORKSPACE), 'Missing the folder ' + WORKSPACE


def user_exists(name):
    return command(['getent', 'passwd', name], success=False).returncode == 0


def groups_of(name):
    """The names of every group a user belongs to."""
    result = command(['id', '-nG', name], success=False)
    return result.stdout.split() if result.returncode == 0 else []


def unit_state(unit, question):
    """`systemctl is-active` or `systemctl is-enabled` for one unit."""
    return command(['systemctl', question, unit], success=False).stdout.strip()


def behavior_check(check):
    result = command(check['args'], success=not check.get('denied', False))
    output = result.stdout.strip()
    if 'equals' in check:
        assert output == check['equals'], 'Command returned an unexpected value'
    for marker in check.get('contains', []):
        assert marker in output, 'Command did not return the expected result'
    return result


def main():
    if not MARKER.is_file() or MARKER.read_text().strip() != LAB:
        sys.exit('Refusing to run outside the lab VM ' + LAB)
    for check in REQUIREMENTS.get('behavior', []):
        if selected(check):
            behavior_check(check)
    extra = DIRECTORY / 'live.py'
    if extra.exists():
        exec(compile(extra.read_text(), str(extra), 'exec'), globals())
    assert SELECTED is None or SELECTED in MATCHED, 'Unknown outcome: ' + SELECTED
    print('PASS: ' + (SELECTED or 'every outcome'))


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, KeyError, ValueError, OSError, subprocess.SubprocessError) as error:
        print('FAIL: ' + str(error))
        sys.exit(1)
