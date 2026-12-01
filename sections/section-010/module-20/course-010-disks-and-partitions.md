# Disks And Partitions

Your server has a new, empty disk, and you want to store data on it. Before you can do that, you must find the right disk and divide it into partitions. A mistake here can wipe the system disk, so this page first shows how to tell the disks apart, and then how to partition the new one with `parted`.

## List the disks

Linux shows each disk as a block device, a special file in `/dev` that gives programs access to the storage. `lsblk` lists the block devices and the partitions on them. It only reads, so it needs no `sudo`. Start `bash` and run it:

```sh
bash
lsblk
```

```text
NAME    MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vda     253:0    0   25G  0 disk 
├─vda1  253:1    0   24G  0 part /
├─vda15 253:15   0   99M  0 part /boot/efi
└─vda16 259:0    0  923M  0 part /boot
vdb     253:16   0    1G  0 disk 
vdc     253:32   0  366K  1 disk 
```

`vda` is the system disk. It has three partitions, and `vda1` is mounted at `/`, the root of the file system. `vdb` is the new disk of 1 GB, with no partitions and no mount point. `vdc` is a small read-only disk (`RO` is `1`) that held the settings of the virtual machine for its first start. The sizes and the small disks can differ on your machine.

## Find a disk by a stable name

The names `vda` and `vdb` come from the order in which Linux finds the disks at boot. When a disk is added or removed, the names can change, and a command meant for the data disk could hit another disk. For that reason, `udev` (the service that creates the device files) also creates stable names in `/dev/disk/by-id/`. They are symbolic links, files that hold the path of another file:

```sh
ls -l /dev/disk/by-id/
```

```text
total 0
lrwxrwxrwx 1 root root 9 Dec  1 12:14 virtio-cargo-disk -> ../../vdb
```

The name `virtio-cargo-disk` comes from the serial number of the disk, `cargo-disk`, and `virtio` is the type of virtual disk. The link points to `vdb`. The rest of this page uses the stable name, so every command reaches this disk, whatever its short name is. The date differs on your machine.

## Read the partition table

A partition is a fixed range of a disk that the system treats as its own device. The partition table, at the start of the disk, lists these ranges. Modern systems use GPT (GUID Partition Table), which allows 128 partitions and disks larger than 2 TB. The older MBR (Master Boot Record) format allows only four primary partitions.

`parted` is the tool that reads and changes partition tables. It needs `sudo`, even to read. `print` shows the table:

```sh
sudo parted /dev/disk/by-id/virtio-cargo-disk print
```

```text
Error: /dev/vdb: unrecognised disk label
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 1074MB
Sector size (logical/physical): 512B/512B
Partition Table: unknown
Disk Flags: 
```

The error is expected: "disk label" is another word for partition table, and the new disk has none. `parted` shows the size in MB (one million bytes), so 1 GiB (1,073,741,824 bytes) shows as `1074MB`.

![Diagram: an empty disk gets a partition table and a partition with parted, then an ext4 file system with mkfs.ext4, then a mount point with mount](images/disk-layers.svg)

## Create a partition table and a partition

The diagram shows the whole path from an empty disk to a folder you can use. The first step creates the partition table. `parted` normally asks questions; `--script` makes it run the command and exit. `mklabel gpt` writes an empty GPT table and prints nothing:

```sh
sudo parted --script /dev/disk/by-id/virtio-cargo-disk mklabel gpt
```

```sh
sudo parted /dev/disk/by-id/virtio-cargo-disk print
```

```text
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 1074MB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags: 

Number  Start  End  Size  File system  Name  Flags

```

The table is now `gpt`, and it has no partitions yet. `mkpart` creates one. It takes a name for the partition, a hint for the file system type, a start and an end:

```sh
sudo parted --script /dev/disk/by-id/virtio-cargo-disk mkpart cargo ext4 1MiB 100%
```

The partition starts at 1 MiB (1,048,576 bytes), which leaves room for the table and lines the partition up with the blocks of the disk. `100%` means "up to the end of the disk". The hint `ext4` does not create a file system; that is a separate step. Print the table again:

```sh
sudo parted /dev/disk/by-id/virtio-cargo-disk print
```

```text
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 1074MB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags: 

Number  Start   End     Size    File system  Name   Flags
 1      1049kB  1073MB  1072MB               cargo

```

Partition 1 has the name `cargo` and no file system yet. The kernel (the program that controls the hardware and runs every other program) now shows it as its own block device, and `udev` adds a stable name with `-part1` at the end:

```sh
lsblk /dev/disk/by-id/virtio-cargo-disk
ls -l /dev/disk/by-id/
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vdb    253:16   0    1G  0 disk 
└─vdb1 253:17   0 1022M  0 part 
total 0
lrwxrwxrwx 1 root root  9 Dec  1 12:14 virtio-cargo-disk -> ../../vdb
lrwxrwxrwx 1 root root 10 Dec  1 12:33 virtio-cargo-disk-part1 -> ../../vdb1
```

`lsblk` shows sizes in MiB and GiB, so the partition is `1022M` here and `1072MB` in `parted`. The change to the partition table is written to the disk at once and survives a reboot.

## Undo a partition

`rm` with the partition number deletes a partition from the table:

```sh
sudo parted --script /dev/disk/by-id/virtio-cargo-disk rm 1
lsblk /dev/disk/by-id/virtio-cargo-disk
```

```text
NAME MAJ:MIN RM SIZE RO TYPE MOUNTPOINTS
vdb  253:16   0   1G  0 disk 
```

The disk still has its empty GPT table. Create the partition again with the same `mkpart` command before you go on, because the next page puts a file system on it.

> [!NOTE]
> Fedora and RHEL use the same `lsblk`, `parted` and `/dev/disk/by-id/` names. On real hardware, the disks are often named `sda` (SATA and SCSI disks) or `nvme0n1` (NVMe disks), and a partition of an NVMe disk is `nvme0n1p1`. `fdisk` and `gdisk` are other tools that change partition tables.

> [!TIP]
> **Why this matters for cloud native:** A Kubernetes node often has a separate disk for container data, such as `/var/lib/containerd`. Storage drivers of a cluster find and partition such disks with the same tools, and they use the stable names, because the short names can change between nodes.

You can now list disks with `lsblk`, find a disk by its stable name in `/dev/disk/by-id/`, and create a GPT partition table and a partition with `parted`. The partition holds no files yet: it needs a file system first.

## Common pitfalls

> [!WARNING]
> - Never run `parted` on the system disk (`vda` here). `mklabel` replaces the partition table of the whole disk, and the data on it is lost.
> - Do not guess `/dev/vdb`. The short names can change; use the name in `/dev/disk/by-id/`.
> - `Error: unrecognised disk label` on a new disk only means it has no partition table yet. Create one with `mklabel gpt`.
> - `parted` without `--script` asks questions and waits for an answer. Add `--script` to run one command and exit.
