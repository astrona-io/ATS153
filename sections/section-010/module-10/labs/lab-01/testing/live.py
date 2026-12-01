# The lab's own checks. check.py runs this file with wants(), answer(),
# read(), stat(), student_shell() and the other helpers defined.
def package_status(name):
    """The dpkg status of one package, or '' when dpkg has no record of it."""
    result = command(['dpkg-query', '-W', '-f=${Status} ${Version}', name], success=False)
    return result.stdout.strip() if result.returncode == 0 else ''

if wants('lab-repo'):
    require_workspace()
    policy = command(['apt-cache', 'policy', 'starport-beacon'], success=False).stdout
    assert 'file:/srv/lab-repo' in policy, 'apt does not know the repository /srv/lab-repo; add it and run apt update'
    assert 'Candidate: 1.2.0' in policy, 'apt has no candidate 1.2.0 for starport-beacon'

if wants('beacon-installed'):
    require_workspace()
    assert package_status('starport-beacon') == 'install ok installed 1.2.0', 'starport-beacon 1.2.0 is not installed'

if wants('legacy-purged'):
    require_workspace()
    assert package_status('starport-legacy') == '', 'dpkg still has a record of starport-legacy; purge it'
    assert not exists('/etc/starport-legacy.conf'), '/etc/starport-legacy.conf is still there'

if wants('package-owner'):
    require_workspace()
    owner = answer('owner.txt').split(':')[0].strip()
    assert owner == 'starport-chronometer', 'owner.txt does not name the package that owns /usr/bin/flight-clock'
