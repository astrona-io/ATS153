# Partition, Format And Mount A Disk — Solution

You solve this lab with `parted`, `mkfs.ext4`, `mount` and `/etc/fstab`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check passes as you finish its task.

## Step 1: look at the starting state

Start `bash` and move into the workspace:

```sh
bash
cd ~/disks-153-010-02-01
```

Look at the data disk by its stable name, and print its partition table:

```sh
lsblk /dev/disk/by-id/virtio-payload-disk
sudo parted /dev/disk/by-id/virtio-payload-disk print
```

```text
NAME MAJ:MIN RM SIZE RO TYPE MOUNTPOINTS
vdb  253:16   0   1G  0 disk 
Error: /dev/vdb: unrecognised disk label
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 1074MB
Sector size (logical/physical): 512B/512B
Partition Table: unknown
Disk Flags: 
```

The disk is empty: it has no partition table. The short name `vdb` and the numbers `253:16` can differ on your machine; the commands below use the stable name only.

## Step 2: partition the disk (check `partition`)

Create a GPT partition table, then one partition from 1 MiB to the end of the disk. Both commands print nothing:

```sh
sudo parted --script /dev/disk/by-id/virtio-payload-disk mklabel gpt
sudo parted --script /dev/disk/by-id/virtio-payload-disk mkpart payload ext4 1MiB 100%
```

Print the table to check it:

```sh
sudo parted /dev/disk/by-id/virtio-payload-disk print
```

```text
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 1074MB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags: 

Number  Start   End     Size    File system  Name     Flags
 1      1049kB  1073MB  1072MB               payload

```

## Step 3: create the file system (check `filesystem`)

Format partition 1 with ext4 and the label `payload`:

```sh
sudo mkfs.ext4 -L payload /dev/disk/by-id/virtio-payload-disk-part1
```

```text
mke2fs 1.47.0 (5-Feb-2023)
Discarding device blocks: done
Creating filesystem with 261632 4k blocks and 65408 inodes
Filesystem UUID: af5a2613-7a68-4005-8d93-98448431361a
Superblock backups stored on blocks: 
	32768, 98304, 163840, 229376

Allocating group tables: done
Writing inode tables: done
Creating journal (4096 blocks): done
Writing superblocks and filesystem accounting information: done

```

The output is shortened: the progress counters before each `done` are left out. The UUID differs on your machine. Check the label and the type:

```sh
sudo blkid /dev/disk/by-id/virtio-payload-disk-part1
```

```text
/dev/disk/by-id/virtio-payload-disk-part1: LABEL="payload" UUID="af5a2613-7a68-4005-8d93-98448431361a" BLOCK_SIZE="4096" TYPE="ext4" PARTLABEL="payload" PARTUUID="d39fb5c6-a80f-4822-8449-2b33d6d0bca4"
```

## Step 4: mount the file system (check `mounted`)

Create the mount point and mount the partition on it:

```sh
sudo mkdir /srv/payload
sudo mount /dev/disk/by-id/virtio-payload-disk-part1 /srv/payload
findmnt /srv/payload
```

```text
TARGET       SOURCE    FSTYPE OPTIONS
/srv/payload /dev/vdb1 ext4   rw,relatime
```

## Step 5: mount it at boot (check `fstab`)

Print the UUID of the file system:

```sh
sudo blkid -s UUID -o value /dev/disk/by-id/virtio-payload-disk-part1
```

```text
af5a2613-7a68-4005-8d93-98448431361a
```

Open `/etc/fstab` with `sudo nano /etc/fstab` and add this line at the end, with your own UUID:

```text
UUID=af5a2613-7a68-4005-8d93-98448431361a /srv/payload ext4 defaults,nofail 0 2
```

Save the file. Make systemd read it again, and check every line:

```sh
sudo systemctl daemon-reload
sudo findmnt --verify
```

```text
Success, no errors or warnings detected
```

To test the line the way the system uses it at boot, unmount the file system and mount everything in `/etc/fstab`:

```sh
sudo umount /srv/payload
sudo mount -a
findmnt /srv/payload
```

```text
TARGET       SOURCE    FSTYPE OPTIONS
/srv/payload /dev/vdb1 ext4   rw,relatime
```

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it with Ctrl+C and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab. To undo the work on your own machine, delete the line from `/etc/fstab`, run `sudo systemctl daemon-reload` and `sudo umount /srv/payload`, then erase the disk with `sudo wipefs -a` on the partition and on the disk.

## Common pitfalls

> [!WARNING]
> - Use the stable name `/dev/disk/by-id/virtio-payload-disk`, never a guessed `/dev/vdb`. Never partition the system disk.
> - Format `virtio-payload-disk-part1`, the partition, not the whole disk.
> - The `/etc/fstab` line must name the file system by `UUID=`. A line with `/dev/vdb1` keeps the `fstab` check red.
> - Run `sudo systemctl daemon-reload` after you change `/etc/fstab`, then `sudo findmnt --verify`.
