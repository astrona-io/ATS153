---
title: Common Mistakes
order: 1
summary: The mistakes that keep a check red in this lab, and how to fix each one.
---

# Common Mistakes

Each mistake below keeps one check red. The fix is one or two commands.

## The file system is on the whole disk

`mkfs.ext4 /dev/disk/by-id/virtio-payload-disk` formats the disk without a partition, and the partition checks stay red. Run `sudo wipefs -a` on the disk, then create the partition table and the partition first, and format `virtio-payload-disk-part1`.

## mkfs.ext4 says the partition does not exist

Right after `mkpart`, `udev` can need a moment to create the link `virtio-payload-disk-part1`. Run `sudo udevadm settle`, or wait a second, and try again.

## The label is wrong

The check wants the label `payload`. Change the label of an existing ext4 file system without formatting it again: `sudo e2label /dev/disk/by-id/virtio-payload-disk-part1 payload`.

## The fstab line uses /dev/vdb1

The check wants `UUID=` in the first field, because the short name can change. Read the UUID with `sudo blkid -s UUID -o value` and put it in the line.

## findmnt --verify reports errors

An `[E]` line names the problem: a mistyped UUID, a missing mount point or a wrong type. Fix the line in `/etc/fstab`, run `sudo systemctl daemon-reload` and check again.
