# Disks, Partitions And Mounts

A server often gets a second disk for data: logs, a database, backups or container images. Linux does not use a new disk on its own. You first divide it into partitions, then put a file system on a partition, and then attach that file system to a folder.

This module walks through those steps on an empty disk in your playground. You find the disk by a stable name, partition it with `parted`, format it with `mkfs.ext4`, mount it with `mount` and make the mount come back at every boot with `/etc/fstab`.

## What you will learn

After this module, you can:

- list disks and partitions with `lsblk` and find a disk by its stable name in `/dev/disk/by-id/`;
- create a GPT partition table and a partition with `parted`;
- create an ext4 file system with `mkfs.ext4` and read its UUID and label with `blkid`;
- mount and unmount a file system and check it with `findmnt` and `df`;
- add a line to `/etc/fstab` that mounts the file system at boot, and check it with `findmnt --verify`.

## How the module is laid out

**Disks And Partitions** finds the empty disk and partitions it. **Filesystems And Mounting** formats the partition and mounts it by hand. **Mounting At Boot** writes the `/etc/fstab` line that mounts it at every start, and cleans the disk up again. A lab follows it, and a short summary and a knowledge check close the module.

## Before you start

You should be able to open a terminal, start `bash`, move between folders with `cd` and edit a file with `nano`. Every command that changes a disk needs `sudo` (a command that runs one command as the administrator user `root`). These commands can destroy data, so read each device name twice before you press Enter.

## Your playground

Your playground is an Ubuntu 24.04 virtual machine. You are logged in as the user `student`. Next to the system disk, it has a second, empty disk of 1 GB with the serial number `cargo-disk`. Every command in this module works on that disk only.

Start your playground now and keep it running while you read:

<!-- astrona:playground -->
