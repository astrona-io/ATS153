#!/usr/bin/env bash
# The reference solution. Runs inside the lab VM from /opt/astrona-lab, as
# the astrona user; every command the learner types runs as student.
set -euo pipefail
lab="ats-153-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM %s\n' "$lab" >&2
  exit 1
fi
lab_directory="$(cd "$(dirname "$0")/.." && pwd)"
source "$lab_directory/bootstrap/helpers.sh"
workspace=/home/student/disks-153-010-02-01
disk=/dev/disk/by-id/virtio-payload-disk
sudo parted --script "$disk" mklabel gpt
sudo parted --script "$disk" mkpart payload ext4 1MiB 100%
sudo udevadm settle
sudo mkfs.ext4 -q -L payload "$disk-part1"
sudo mkdir -p /srv/payload
sudo mount "$disk-part1" /srv/payload
uuid="$(sudo blkid -s UUID -o value "$disk-part1")"
echo "UUID=$uuid /srv/payload ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab >/dev/null
sudo systemctl daemon-reload
sudo umount /srv/payload
sudo mount -a
