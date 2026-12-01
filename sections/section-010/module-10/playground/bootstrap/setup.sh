#!/usr/bin/env bash
# Runs inside the playground VM as the astrona user (Install Software With apt). astrona copies
# only this file into the VM, so the helper functions are inlined below.
set -euo pipefail
getent passwd student >/dev/null || { printf 'The VM has no student user\n' >&2; exit 1; }

# Helper functions for the setup and solution scripts of a Linux lab.
# The scripts run inside the lab VM as the VM administrator user (astrona),
# which has passwordless sudo. The learner logs in as student, so every file
# in the workspace is written as student.

student_home=/home/student

# Run a command as student, with student's HOME.
as_student() {
  sudo -u student -H "$@"
}

# Run a bash command line as student: student_bash '<commands>'
student_bash() {
  sudo -u student -H bash -c "$1"
}

# Write standard input to a file that student owns, creating its folders:
# student_file <path> [mode]
student_file() {
  local path="$1" mode="${2:-0644}"
  as_student mkdir -p "$(dirname "$path")"
  as_student tee "$path" >/dev/null
  as_student chmod "$mode" "$path"
}

# Write standard input to a file that root owns, creating its folders:
# root_file <path> [mode]
root_file() {
  local path="$1" mode="${2:-0644}"
  sudo mkdir -p "$(dirname "$path")"
  sudo tee "$path" >/dev/null
  sudo chmod "$mode" "$path"
}

# Start a fresh, empty workspace folder that student owns: new_workspace <path>
new_workspace() {
  sudo rm -rf "$1"
  as_student mkdir -p "$1"
}

# The base image greets every login with a long message about its
# Kubernetes tools. A Linux course does not use them, so hide it.
quiet_login_message() {
  sudo chmod -x /etc/update-motd.d/99-astrona-* 2>/dev/null || true
}

# Install Ubuntu packages that are missing: ensure_packages <package>...
# apt checks every package against the signed Ubuntu 24.04 package lists.
ensure_packages() {
  local missing=() package
  for package in "$@"; do
    dpkg-query -W -f='${Status}' "$package" 2>/dev/null | grep -q 'install ok installed' ||
      missing+=("$package")
  done
  [[ ${#missing[@]} -eq 0 ]] && return 0
  sudo DEBIAN_FRONTEND=noninteractive apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${missing[@]}" >/dev/null
}

# Make sure `man`, `apropos` and the manual pages work. Ubuntu cloud images
# can ship without manual pages; they then come back from the Ubuntu archive.
# mandb builds the index that apropos and `man -k` search.
ensure_manuals() {
  if [[ ! -f "$(man -w ls 2>/dev/null)" ]]; then
    sudo rm -f /etc/dpkg/dpkg.cfg.d/excludes
    if [[ "$(dpkg-divert --truename /usr/bin/man)" != /usr/bin/man ]]; then
      sudo rm -f /usr/bin/man
      sudo dpkg-divert --quiet --local --rename --remove /usr/bin/man
    fi
    sudo DEBIAN_FRONTEND=noninteractive apt-get update -qq
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --reinstall \
      man-db manpages less coreutils >/dev/null
  fi
  sudo mandb --quiet >/dev/null 2>&1 || true
  [[ -f "$(man -w ls)" ]]
}

# --- The playground -------------------------------------------------------
quiet_login_message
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
