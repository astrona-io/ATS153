#!/usr/bin/env bash
# Runs inside the lab VM from /opt/astrona-lab, as the astrona user.
# Builds the starting state of the lab.
set -euo pipefail
lab="ats-153-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM %s\n' "$lab" >&2
  exit 1
fi
lab_directory="$(cd "$(dirname "$0")/.." && pwd)"
source "$lab_directory/bootstrap/helpers.sh"
workspace=/home/student/ssh-153-010-03-01
quiet_login_message
new_workspace "$workspace"

# This VM is the workstation of the lab; the server is 10.30.1.20.
sudo hostnamectl set-hostname workstation
if ! grep -q '[[:space:]]workstation$' /etc/hosts; then
  echo '127.0.1.1 workstation' | sudo tee -a /etc/hosts >/dev/null
fi

printf 'flight 12: 3 crates\nflight 14: 5 crates\n' | student_file "$workspace/flight-manifest.txt"

# Start without a key pair, client configuration or saved host keys. Keep
# authorized_keys: the browser terminal logs in to this VM with it.
sudo rm -f "$student_home/.ssh/id_ed25519" "$student_home/.ssh/id_ed25519.pub" \
  "$student_home/.ssh/config" "$student_home/.ssh/known_hosts" "$student_home/.ssh/known_hosts.old"

# Wait until the SSH server of the server VM answers.
for attempt in $(seq 1 60); do
  if timeout 3 bash -c '</dev/tcp/10.30.1.20/22' 2>/dev/null; then
    exit 0
  fi
  sleep 5
done
printf 'The server 10.30.1.20 does not answer on port 22\n' >&2
exit 1
