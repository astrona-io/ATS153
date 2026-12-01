# The lab's own checks. check.py runs this file with wants(), answer(),
# read(), stat(), student_shell() and the other helpers defined.
SERVER = '10.30.1.20'
KEY = '/home/student/.ssh/id_ed25519'
PUBLIC_KEY = KEY + '.pub'
CONFIG = '/home/student/.ssh/config'
MANIFEST = WORKSPACE + '/flight-manifest.txt'
# The grader logs in as student, the way the learner does, but never with a
# password and without changing the learner's known_hosts.
GRADER_SSH = ['-o', 'BatchMode=yes', '-o', 'ConnectTimeout=5',
              '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null',
              '-o', 'LogLevel=ERROR', '-o', 'PasswordAuthentication=no',
              '-o', 'KbdInteractiveAuthentication=no']


def require_key():
    assert exists(KEY), 'Missing the private key ' + KEY
    assert exists(PUBLIC_KEY), 'Missing the public key ' + PUBLIC_KEY


def with_key(script):
    """Run a command as ops on the server with student's key only."""
    return as_student('ssh', *GRADER_SSH, '-o', 'IdentitiesOnly=yes', '-i', KEY,
                      'ops@' + SERVER, script, success=False)


def require_key_login():
    assert with_key('true').returncode == 0, \
        'ops@' + SERVER + ' does not accept the key ' + KEY + ' without a password'


if wants('key-pair'):
    require_workspace()
    require_key()
    assert stat(KEY, '%U') == 'student', 'The private key must belong to student'
    assert stat(KEY, '%a') == '600', 'The private key must have the mode 600'
    public = read(PUBLIC_KEY).split()
    assert public and public[0] == 'ssh-ed25519', 'The public key is not an Ed25519 key'
    derived = as_student('ssh-keygen', '-y', '-P', '', '-f', KEY, success=False)
    assert derived.returncode == 0, 'The private key must have an empty passphrase'
    assert derived.stdout.split()[:2] == public[:2], 'The public key does not belong to the private key'

if wants('key-login'):
    require_workspace()
    require_key()
    require_key_login()
    authorized = with_key('cat ~/.ssh/authorized_keys').stdout
    assert read(PUBLIC_KEY).split()[1] in authorized, \
        'The public key is not in ~/.ssh/authorized_keys of ops'

if wants('ssh-config'):
    require_workspace()
    require_key()
    assert exists(CONFIG), 'Missing ' + CONFIG
    resolved = as_student('ssh', '-G', 'depot', success=False)
    assert resolved.returncode == 0, 'ssh cannot read ' + CONFIG
    settings = dict(line.split(' ', 1) for line in resolved.stdout.splitlines() if ' ' in line)
    assert settings.get('hostname') == SERVER, 'The name depot does not point to HostName ' + SERVER
    assert settings.get('user') == 'ops', 'The name depot does not log in as User ops'
    login = as_student('ssh', *GRADER_SSH, 'depot', 'true', success=False)
    assert login.returncode == 0, 'ssh depot does not log in with the key'

if wants('copy-file'):
    require_workspace()
    require_key()
    original = read(MANIFEST)
    require_key_login()
    copy = with_key('cat ~/flight-manifest.txt')
    assert copy.returncode == 0, 'Missing flight-manifest.txt in the home folder of ops on ' + SERVER
    assert copy.stdout == original, 'The copy on the server differs from ' + MANIFEST
