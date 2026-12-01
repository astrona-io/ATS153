#!/usr/bin/env bash
# Runs inside the lab VM from /opt/astrona-lab, as the astrona user.
# Builds the starting state of the lab.
set -euo pipefail
lab="ats-153-lab-010-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM %s\n' "$lab" >&2
  exit 1
fi
lab_directory="$(cd "$(dirname "$0")/.." && pwd)"
source "$lab_directory/bootstrap/helpers.sh"
workspace=/home/student/packages-153-010-01-01
quiet_login_message
new_workspace "$workspace"
# Wait until the automatic package jobs that start with the VM are done, so
# they do not hold the dpkg lock.
wait_for_package_jobs() {
  local attempt
  for attempt in $(seq 1 120); do
    if ! systemctl is-active --quiet apt-daily.service apt-daily-upgrade.service; then
      return 0
    fi
    sleep 5
  done
}

# Build one small package into the local repository /srv/lab-repo:
# build_package <name> <version> <description> <program> <program output> [<configuration file>]
build_package() {
  local name="$1" version="$2" description="$3" program="$4" output="$5" configuration="${6:-}"
  local package_root
  package_root="$(mktemp -d)"
  mkdir -p "$package_root/DEBIAN" "$package_root/usr/bin"
  printf '#!/bin/sh\necho "%s"\n' "$output" > "$package_root/usr/bin/$program"
  if [[ -n "$configuration" ]]; then
    mkdir -p "$package_root/etc"
    printf 'interval=30\n' > "$package_root/etc/$configuration"
    echo "/etc/$configuration" > "$package_root/DEBIAN/conffiles"
  fi
  cat > "$package_root/DEBIAN/control" <<CONTROL
Package: $name
Version: $version
Architecture: all
Maintainer: Starport Lab <lab@starport.invalid>
Description: $description
CONTROL
  chmod -R u=rwX,go=rX "$package_root"
  chmod 0755 "$package_root/usr/bin/$program"
  sudo dpkg-deb --root-owner-group --build "$package_root" "/srv/lab-repo/${name}_${version}_all.deb" >/dev/null
  rm -rf "$package_root"
}

# The local repository: three packages and the index files apt reads. apt
# does not know the repository yet; adding it is the learner's first step.
sudo rm -rf /srv/lab-repo
sudo rm -f /etc/apt/sources.list.d/lab-repo.list
sudo mkdir -p /srv/lab-repo
build_package starport-legacy 0.9.0 'Old beacon of the starport (replaced by starport-beacon)' \
  starport-legacy 'starport legacy beacon: version 0.9.0' starport-legacy.conf
build_package starport-chronometer 2.1.0 'Clock for the starport flight plans' \
  flight-clock 'flight clock: next launch window at 06:00 UTC'
build_package starport-beacon 1.2.0 'Beacon that reports the starport status' \
  starport-beacon 'starport beacon: all systems normal'
(cd /srv/lab-repo && apt-ftparchive packages . | sudo tee Packages >/dev/null)
(cd /srv/lab-repo && apt-ftparchive release . | sudo tee Release >/dev/null)

# Two of the packages are already installed, straight from their files.
wait_for_package_jobs
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq -o DPkg::Lock::Timeout=600 \
  /srv/lab-repo/starport-legacy_0.9.0_all.deb /srv/lab-repo/starport-chronometer_2.1.0_all.deb >/dev/null
