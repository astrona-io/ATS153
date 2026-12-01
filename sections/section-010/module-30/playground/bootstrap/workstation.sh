#!/usr/bin/env bash
# Runs inside the workstation VM of the playground as the astrona user
# (Remote Access With SSH). astrona copies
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
# This VM is the workstation of the playground; the server is 10.30.1.20.
sudo hostnamectl set-hostname workstation
if ! grep -q '[[:space:]]workstation$' /etc/hosts; then
  echo '127.0.1.1 workstation' | sudo tee -a /etc/hosts >/dev/null
fi

# Start without a key pair, client configuration or saved host keys. Keep
# authorized_keys: the browser terminal logs in to this VM with it.
sudo rm -f "$student_home/.ssh/id_ed25519" "$student_home/.ssh/id_ed25519.pub" \
  "$student_home/.ssh/config" "$student_home/.ssh/known_hosts" "$student_home/.ssh/known_hosts.old"
