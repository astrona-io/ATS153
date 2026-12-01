# Summary

Linux shows every disk as a block device in `/dev`. `lsblk` lists the disks and their partitions. Short names such as `vdb` come from the order in which the disks are found and can change, so `udev` also creates stable names in `/dev/disk/by-id/`, built from the serial number of the disk.

A disk is used in layers. `parted` writes a partition table (GPT on modern systems) and creates partitions, which are fixed ranges of the disk. `mkfs.ext4` creates a file system on a partition and gives it a UUID; `-L` adds a label. `blkid` and `lsblk -f` show the type, the label and the UUID. `mount` attaches the file system to an empty folder, the mount point, and `umount` detaches it. `findmnt` and `df -h` show what is mounted and how much space is free.

A mount made by hand is gone after a reboot. A line in `/etc/fstab` makes it permanent. It has six fields: the device, best named by `UUID=`, the mount point, the type, the options, the dump flag and the check order. `nofail` lets the server start when the disk is missing. After every change, `systemctl daemon-reload`, `findmnt --verify` and `mount -a` test the file before the next boot.

- `lsblk`, `/dev/disk/by-id/`: find the disk.
- `parted --script <disk> mklabel gpt` and `mkpart`: partition it.
- `mkfs.ext4 -L <label> <partition>`, `blkid`: create and read the file system.
- `mount`, `umount`, `findmnt`, `df -h`: attach, detach and check it.
- `/etc/fstab`, `findmnt --verify`, `mount -a`: mount it at every boot.

<!-- astrona:playground:destroy -->
