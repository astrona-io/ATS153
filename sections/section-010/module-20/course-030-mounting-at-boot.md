# Mounting At Boot

A mount made with `mount` is gone after a reboot. A server must find its data disk again at every start, without anyone typing a command. The file `/etc/fstab` (file system table) lists the file systems that the system mounts at boot. This page adds a line for the cargo file system, checks it, and then cleans the disk up again.

Start `bash`. The commands below use the ext4 file system with the label `cargo` on the partition `virtio-cargo-disk-part1`, and the empty folder `/mnt/cargo`. Unmount the file system if it is still mounted:

```sh
bash
sudo umount /mnt/cargo
```

If the file system is not mounted, `umount` prints `umount: /mnt/cargo: not mounted.`, which is fine here.

## Read /etc/fstab

Every line of `/etc/fstab` describes one file system. Look at the file before you change it:

```sh
cat /etc/fstab
```

```text
LABEL=cloudimg-rootfs	/	 ext4	discard,commit=30,errors=remount-ro	0 1
LABEL=BOOT	/boot	ext4	defaults	0 2
LABEL=UEFI	/boot/efi	vfat	umask=0077	0 1
```

Each line has six fields, separated by spaces or tabs. The first line mounts the file system with the label `cloudimg-rootfs` at `/`. The diagram shows the six fields of the line you add next.

![Diagram: the six fields of an fstab line are the device by UUID, the mount point, the file system type, the mount options, the dump flag and the check order](images/fstab-fields.svg)

The first field names the device. A short name such as `/dev/vdb1` can change between boots, so use the UUID or the label of the file system, which stay the same. The fifth field is an old backup flag and is almost always `0`. The sixth field sets the order in which `fsck` checks the file systems at boot: `1` for the root file system, `2` for the others, and `0` for no check.

## Find the UUID

`blkid` with `-s UUID -o value` prints only the UUID, which is easy to copy:

```sh
sudo blkid -s UUID -o value /dev/disk/by-id/virtio-cargo-disk-part1
```

```text
4c073ebc-6798-4591-9df4-29a9c035be94
```

The UUID differs on your machine. Use your own in the next step.

## Add the line

`/etc/fstab` belongs to `root`. Open it in `nano` with `sudo`, and add this line at the end, with your own UUID:

```sh
sudo nano /etc/fstab
```

```text
UUID=4c073ebc-6798-4591-9df4-29a9c035be94 /mnt/cargo ext4 defaults,nofail 0 2
```

`defaults` turns on the normal options, such as `rw`. `nofail` matters on a server: without it, the system stops at boot in an emergency shell when the disk is missing. With it, the server starts without the disk. Save with Ctrl+O and Enter, and leave `nano` with Ctrl+X.

## Check the line before a reboot

A wrong line in `/etc/fstab` can stop the next boot. `findmnt --verify` reads the file and checks every line without mounting anything:

```sh
sudo findmnt --verify
```

```text
   [W] your fstab has been modified, but systemd still uses the old version;
       use 'systemctl daemon-reload' to reload

0 parse errors, 0 errors, 1 warning
```

systemd, the program that starts the services at boot, turns each line of `/etc/fstab` into a mount unit. The warning says that it has not read the new line yet. `systemctl daemon-reload` makes it read the file again:

```sh
sudo systemctl daemon-reload
sudo findmnt --verify
```

```text
Success, no errors or warnings detected
```

A line with a mistake gives errors instead. For example, a line `UUID=0000 /mnt/nothing ext4 defaults 0 2` names a UUID and a folder that do not exist:

```text
/mnt/nothing
   [E] unreachable on boot required target: No such file or directory
   [E] unreachable on boot required source: UUID=0000
```

Fix every `[E]` line before you restart the server.

## Mount from /etc/fstab

`mount -a` mounts every file system in `/etc/fstab` that is not mounted yet. It is the same work the system does at boot, so it is a safe test of the new line:

```sh
sudo mount -a
findmnt /mnt/cargo
cat /mnt/cargo/manifest.txt
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/cargo /dev/vdb1 ext4   rw,relatime
crate 7: 42 kg
```

The file system is mounted, and the file you wrote earlier is there. You can also mount one entry by naming only its mount point, as in `sudo mount /mnt/cargo`; `mount` reads the rest from `/etc/fstab`. From now on, the system mounts the file system at every boot.

## Clean up

To undo everything, work backwards. Open `/etc/fstab` with `sudo nano /etc/fstab`, delete the `UUID=` line you added, and save. Then make systemd read the file again and unmount the file system:

```sh
sudo systemctl daemon-reload
sudo umount /mnt/cargo
```

`wipefs -a` erases the signature of the file system on the partition, and then the partition table of the disk. `parted rm 1` deletes the partition in between:

```sh
sudo wipefs -a /dev/disk/by-id/virtio-cargo-disk-part1
sudo parted --script /dev/disk/by-id/virtio-cargo-disk rm 1
sudo wipefs -a /dev/disk/by-id/virtio-cargo-disk
```

```text
/dev/disk/by-id/virtio-cargo-disk-part1: 2 bytes were erased at offset 0x00000438 (ext4): 53 ef
/dev/disk/by-id/virtio-cargo-disk: 8 bytes were erased at offset 0x00000200 (gpt): 45 46 49 20 50 41 52 54
/dev/disk/by-id/virtio-cargo-disk: 8 bytes were erased at offset 0x3ffffe00 (gpt): 45 46 49 20 50 41 52 54
/dev/disk/by-id/virtio-cargo-disk: 2 bytes were erased at offset 0x000001fe (PMBR): 55 aa
/dev/disk/by-id/virtio-cargo-disk: calling ioctl to re-read partition table: Success
```

GPT keeps a copy of its table at the end of the disk, so `wipefs` erases two `gpt` signatures. Remove the empty mount point with `sudo rmdir /mnt/cargo`. The disk is empty again.

> [!NOTE]
> Fedora and RHEL use the same `/etc/fstab` format, `findmnt --verify` and `systemctl daemon-reload`. A line for an XFS file system has `xfs` in the third field and `0` in the sixth, because XFS is not checked by `fsck` at boot.

> [!TIP]
> **Why this matters for Cloud Native:** On a Kubernetes node, `/etc/fstab` mounts the disks the node itself needs, such as the container data disk. The kubelet mounts the volumes of Pods on its own at run time; they never appear in `/etc/fstab`.

You now know the six fields of an `/etc/fstab` line, why the device is named by UUID, why `nofail` protects the boot, and how `findmnt --verify`, `systemctl daemon-reload` and `mount -a` test a new line before the next reboot.

## Common pitfalls

> [!WARNING]
> - A typing mistake in `/etc/fstab` can stop the next boot. Run `sudo findmnt --verify` and `sudo mount -a` after every change.
> - Without `nofail`, a missing data disk stops the boot in an emergency shell. Add `nofail` to every disk that the system does not need to start.
> - Do not use `/dev/vdb1` in `/etc/fstab`: the short name can change. Use `UUID=` or `LABEL=`.
> - The mount point must exist before `mount -a`. Create it with `sudo mkdir` first.
