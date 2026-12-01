#!/usr/bin/env bash
# The reference solution. Runs inside the lab VM from /opt/astrona-lab, as
# the astrona user; every command the learner types runs as student.
set -euo pipefail
lab="ats-153-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM %s\n' "$lab" >&2
  exit 1
fi
lab_directory="$(cd "$(dirname "$0")/.." && pwd)"
source "$lab_directory/bootstrap/helpers.sh"
workspace=/home/student/ssh-153-010-03-01
for attempt in $(seq 1 60); do
  timeout 3 bash -c '</dev/tcp/10.30.1.20/22' 2>/dev/null && break
  sleep 5
done

# Task 1: an Ed25519 key pair without a passphrase.
as_student ssh-keygen -q -t ed25519 -N '' -f "$student_home/.ssh/id_ed25519"

# Task 2: install the public key for ops. ssh-copy-id reads the password
# from a small SSH_ASKPASS program, because the script has no terminal.
askpass=$(mktemp)
printf '#!/bin/sh\necho starport-ops\n' > "$askpass"
chmod 0755 "$askpass"
# The server VM may still be creating ops, so try a few times.
for attempt in $(seq 1 12); do
  if as_student env SSH_ASKPASS="$askpass" SSH_ASKPASS_REQUIRE=force \
    setsid -w ssh-copy-id -o StrictHostKeyChecking=accept-new ops@10.30.1.20 </dev/null; then
    break
  fi
  sleep 10
done
rm -f "$askpass"

# Task 3: the short name depot.
printf 'Host depot\n    HostName 10.30.1.20\n    User ops\n' | student_file "$student_home/.ssh/config" 0600

# Task 4: copy the manifest to the home folder of ops.
as_student scp "$workspace/flight-manifest.txt" depot:
