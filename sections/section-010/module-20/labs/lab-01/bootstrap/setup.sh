#!/usr/bin/env bash
# Runs inside the lab VM from /opt/astrona-lab, as the astrona user.
# Builds the starting state of the lab.
set -euo pipefail
lab="ats-153-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM %s\n' "$lab" >&2
  exit 1
fi
lab_directory="$(cd "$(dirname "$0")/.." && pwd)"
source "$lab_directory/bootstrap/helpers.sh"
workspace=/home/student/disks-153-010-02-01
quiet_login_message
new_workspace "$workspace"

# The empty data disk comes from runtime.qemu[].extraDisks with the serial
# payload-disk. Make sure it is there and holds nothing yet.
disk=/dev/disk/by-id/virtio-payload-disk
for attempt in $(seq 1 30); do
  [[ -e "$disk" ]] && break
  sleep 2
done
if [[ ! -e "$disk" ]]; then
  printf 'The lab disk %s is missing\n' "$disk" >&2
  exit 1
fi
sudo wipefs -qa "$disk"
sudo udevadm settle
sudo rm -rf /srv/payload
sudo sed -i '\#/srv/payload#d' /etc/fstab
sudo systemctl daemon-reload
