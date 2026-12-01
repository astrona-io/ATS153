# Starting Environment

The lab VM runs Ubuntu 24.04. Next to the system disk, it has an empty data disk of 1 GB with the serial number `payload-disk`. `udev` names it `/dev/disk/by-id/virtio-payload-disk`. The disk has no partition table and no file system, the folder `/srv/payload` does not exist, and `/etc/fstab` holds only the lines of the system disk. The workspace `~/disks-153-010-02-01` is empty.

Partition the disk, create a file system, mount it and make the mount survive a reboot.
