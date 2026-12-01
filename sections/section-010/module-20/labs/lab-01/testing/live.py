# The lab's own checks. check.py runs this file with wants(), answer(),
# read(), stat(), student_shell() and the other helpers defined.
DISK = '/dev/disk/by-id/virtio-payload-disk'
PART = DISK + '-part1'
MOUNT_POINT = '/srv/payload'


def device_value(*args):
    """One value from a sudo command about a device, or '' when it fails."""
    result = command(['sudo', *args], success=False)
    return result.stdout.strip() if result.returncode == 0 else ''


def require_partition():
    assert exists(DISK), 'The lab disk ' + DISK + ' is missing'
    assert exists(PART), 'The disk has no partition 1 (' + PART + ')'


if wants('partition'):
    require_workspace()
    require_partition()
    assert device_value('lsblk', '-dno', 'PTTYPE', DISK) == 'gpt', 'The disk has no GPT partition table'
    types = device_value('lsblk', '-lno', 'TYPE', DISK).split()
    assert types.count('part') == 1, 'The disk must hold exactly one partition'

if wants('filesystem'):
    require_workspace()
    require_partition()
    assert device_value('blkid', '-s', 'TYPE', '-o', 'value', PART) == 'ext4', 'Partition 1 holds no ext4 file system'
    assert device_value('blkid', '-s', 'LABEL', '-o', 'value', PART) == 'payload', 'The file system does not have the label payload'

if wants('mounted'):
    require_workspace()
    require_partition()
    source = device_value('findmnt', '-n', '-o', 'SOURCE', '--mountpoint', MOUNT_POINT)
    assert source, 'Nothing is mounted at ' + MOUNT_POINT
    assert device_value('realpath', source) == device_value('realpath', PART), \
        MOUNT_POINT + ' holds another device, not partition 1 of the lab disk'

if wants('fstab'):
    require_workspace()
    require_partition()
    uuid = device_value('blkid', '-s', 'UUID', '-o', 'value', PART)
    assert uuid, 'Partition 1 holds no file system with a UUID'
    entries = [line.split() for line in read('/etc/fstab').splitlines()
               if line.strip() and not line.lstrip().startswith('#')]
    matches = [fields for fields in entries if len(fields) >= 3 and fields[1] == MOUNT_POINT]
    assert len(matches) == 1, '/etc/fstab needs exactly one line for ' + MOUNT_POINT
    fields = matches[0]
    assert fields[0].replace('"', '') == 'UUID=' + uuid, 'The /etc/fstab line must name the file system by its UUID'
    assert fields[2] == 'ext4', 'The /etc/fstab line must have the type ext4'
    verify = command(['sudo', 'findmnt', '--verify'], success=False)
    assert verify.returncode == 0, 'findmnt --verify reports errors in /etc/fstab'
