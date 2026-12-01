# Partition, Format And Mount A Disk

The server has a new, empty data disk with the serial number `payload-disk`, at `/dev/disk/by-id/virtio-payload-disk`. The team wants it ready for payload data at `/srv/payload`, also after a reboot.

1. Give the disk a GPT partition table with one partition.
2. Create an ext4 file system with the label `payload` on that partition.
3. Mount the file system at `/srv/payload`.
4. Add a line to `/etc/fstab` that mounts it at `/srv/payload` at boot, with the file system named by its UUID, so that `findmnt --verify` finds no errors.

You are done when `astrona submit --watch` shows every check passing. Do not change the system disk or the other lines of `/etc/fstab`.
