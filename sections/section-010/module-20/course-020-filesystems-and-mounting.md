# Filesystems And Mounting

A partition is only a range of the disk. To store files on it, you need a file system: the structure that records the names of files and folders, their owners and permissions, and where their data lies on the disk. Then you attach the file system to a folder, so that programs can reach it. This page does both on the partition `virtio-cargo-disk-part1` in your playground.

Start `bash` and check that the partition exists:

```sh
bash
lsblk /dev/disk/by-id/virtio-cargo-disk
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vdb    253:16   0    1G  0 disk 
└─vdb1 253:17   0 1022M  0 part 
```

## Create a file system

ext4 is the standard file system of Ubuntu. `mkfs.ext4` creates one on a partition. This is also called formatting the partition, and it erases everything on it. `-L` gives the file system a label, a short name you can use to find it again:

```sh
sudo mkfs.ext4 -L cargo /dev/disk/by-id/virtio-cargo-disk-part1
```

```text
mke2fs 1.47.0 (5-Feb-2023)
Discarding device blocks: done
Creating filesystem with 261632 4k blocks and 65408 inodes
Filesystem UUID: 4c073ebc-6798-4591-9df4-29a9c035be94
Superblock backups stored on blocks: 
	32768, 98304, 163840, 229376

Allocating group tables: done
Writing inode tables: done
Creating journal (4096 blocks): done
Writing superblocks and filesystem accounting information: done

```

The output is shortened: the progress counters before each `done` are left out. `mkfs.ext4` divides the partition into blocks of 4 KiB and creates the inodes (the records that describe each file). It also gives the file system a UUID (Universally Unique Identifier), a random number that names this file system and no other. The UUID differs on your machine.

`blkid` prints the label, the UUID and the type of a file system. It needs `sudo` to read the device:

```sh
sudo blkid /dev/disk/by-id/virtio-cargo-disk-part1
```

```text
/dev/disk/by-id/virtio-cargo-disk-part1: LABEL="cargo" UUID="4c073ebc-6798-4591-9df4-29a9c035be94" BLOCK_SIZE="4096" TYPE="ext4" PARTLABEL="cargo" PARTUUID="d9e8d02d-6335-46bc-bec3-8939fbf20608"
```

`LABEL` and `UUID` belong to the file system. `PARTLABEL` and `PARTUUID` belong to the GPT partition: `PARTLABEL` is the name you gave with `mkpart`. `lsblk -f` shows the same facts for a whole disk, without `sudo`:

```sh
lsblk -f /dev/disk/by-id/virtio-cargo-disk
```

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb                                                                         
└─vdb1 ext4   1.0   cargo 4c073ebc-6798-4591-9df4-29a9c035be94                
```

## Mount the file system

Linux has one tree of folders that starts at `/`. To use a file system, you mount it: you attach it to a folder of that tree, called the mount point. After that, every file in the folder lives on the new file system. By custom, file systems you mount by hand go under `/mnt`. Create the mount point; `mkdir` prints nothing:

```sh
sudo mkdir /mnt/cargo
```

`mount` takes the device and the mount point. It finds the file system type on its own:

```sh
sudo mount /dev/disk/by-id/virtio-cargo-disk-part1 /mnt/cargo
```

`mount` prints nothing when it works. `findmnt` shows what is mounted at a folder, and `df -h` shows the size and the free space of the file system:

```sh
findmnt /mnt/cargo
df -h /mnt/cargo
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/cargo /dev/vdb1 ext4   rw,relatime
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb1       988M   24K  921M   1% /mnt/cargo
```

`findmnt` shows the short name `/dev/vdb1`, because the kernel resolves the symbolic link. `rw` means you can read and write. The file system is smaller than the partition, because ext4 keeps space for its own records and reserves 5% for `root`.

## Use the new file system

A new ext4 file system belongs to `root` and holds one folder, `lost+found`, where the repair tool `fsck` puts pieces of damaged files. Give the mount point to `student`, so that you can write without `sudo`, and create a file:

```sh
sudo chown student:student /mnt/cargo
echo 'crate 7: 42 kg' > /mnt/cargo/manifest.txt
ls -l /mnt/cargo
```

```text
total 20
drwx------ 2 root    root    16384 Dec  1 12:32 lost+found
-rw-rw-r-- 1 student student    15 Dec  1 12:32 manifest.txt
```

The owner of the mount point is stored in the file system itself, so the change stays with it. The dates differ on your machine.

## Unmount and undo

`umount` (without an "n" after the "u") detaches the file system. The file stays on the partition, and the folder `/mnt/cargo` is empty again:

```sh
sudo umount /mnt/cargo
ls /mnt/cargo
```

`ls` prints nothing. Mount the partition again with the same `mount` command, and `manifest.txt` is back. A mount made with `mount` does not survive a reboot; the next page shows how to make it permanent. To remove the file system itself, unmount it and run `sudo wipefs -a /dev/disk/by-id/virtio-cargo-disk-part1`, which erases the signature of the file system.

> [!NOTE]
> Fedora and RHEL use the same `mount`, `umount`, `findmnt` and `blkid`. RHEL formats new disks with XFS by default (`sudo mkfs.xfs -L cargo <device>`), and Fedora Workstation uses Btrfs. ext4 works on both.

> [!TIP]
> **Why this matters for Cloud Native:** A container sees its own tree of folders, built from mounts. A Kubernetes volume is a file system that the kubelet (the agent on each node) mounts into the container. `kubectl exec <pod> -- df -h` shows those mounts from inside the container.

You can now create an ext4 file system with `mkfs.ext4`, read its UUID and label with `blkid`, mount it with `mount`, check it with `findmnt` and `df`, and detach it with `umount`.

## Common pitfalls

> [!WARNING]
> - `mkfs.ext4` erases the partition at once and does not ask. Check the device name with `lsblk` before you run it.
> - Mounting the whole disk instead of the partition fails with `mount: /mnt/cargo: wrong fs type, bad option, bad superblock on /dev/vdb, missing codepage or helper program, or other error.` Mount `virtio-cargo-disk-part1`.
> - `umount` fails with `umount: /mnt/cargo: target is busy.` while a shell or program still uses the folder. Leave it with `cd` first.
> - Mounting over a folder that already holds files hides those files until you unmount. Use an empty folder as the mount point.
