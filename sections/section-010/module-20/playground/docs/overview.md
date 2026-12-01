# Guided Practice: Partition And Mount A Disk

This is a playground, not a lab. Nothing is graded. Use it to follow the commands on the module pages.

## Starting state

The virtual machine runs Ubuntu 24.04. You are logged in as the user `student`, who can use `sudo`. Next to the system disk, the machine has an empty data disk of 1 GB with the serial number `cargo-disk`, at `/dev/disk/by-id/virtio-cargo-disk`. It has no partition table and no file system, and the folder `/mnt/cargo` does not exist.

The terminal starts in the small shell `sh`. Start `bash` first:

```sh
bash
```

## Things to try

1. Look at `lsblk` and `ls -l /dev/disk/by-id/`, then `sudo parted /dev/disk/by-id/virtio-cargo-disk print`.
2. Create a partition table and a partition with `sudo parted --script /dev/disk/by-id/virtio-cargo-disk mklabel gpt` and `sudo parted --script /dev/disk/by-id/virtio-cargo-disk mkpart cargo ext4 1MiB 100%`.
3. Format the partition with `sudo mkfs.ext4 -L cargo /dev/disk/by-id/virtio-cargo-disk-part1` and read it with `sudo blkid` and `lsblk -f`.
4. Create `/mnt/cargo`, mount the partition on it, and check it with `findmnt /mnt/cargo` and `df -h /mnt/cargo`.
5. Add a `UUID=` line for `/mnt/cargo` to `/etc/fstab` with `sudo nano`, then run `sudo systemctl daemon-reload`, `sudo findmnt --verify` and `sudo mount -a`.

Work only on `virtio-cargo-disk`. Never run `parted`, `mkfs.ext4` or `wipefs` on the system disk.

## Clean up

Delete your line from `/etc/fstab`, run `sudo systemctl daemon-reload` and `sudo umount /mnt/cargo`. Erase the disk with `sudo wipefs -a /dev/disk/by-id/virtio-cargo-disk-part1`, `sudo parted --script /dev/disk/by-id/virtio-cargo-disk rm 1` and `sudo wipefs -a /dev/disk/by-id/virtio-cargo-disk`, and remove the folder with `sudo rmdir /mnt/cargo`. Leave `bash` with `exit`. The playground is removed when you finish the module.
