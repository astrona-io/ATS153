#!/usr/bin/env bash
# Runs inside the server VM (10.30.1.20) as the astrona user, which has
# passwordless sudo. astrona copies only this file into the VM. It builds the
# server side of the playground: the user ops with a password, and an SSH server that
# accepts passwords, so that the learner can install a key with ssh-copy-id.
set -euo pipefail

# Hide the long login message of the base image about its Kubernetes tools.
sudo chmod -x /etc/update-motd.d/99-astrona-* 2>/dev/null || true

sudo hostnamectl set-hostname server
if ! grep -q '[[:space:]]server$' /etc/hosts; then
  echo '127.0.1.1 server' | sudo tee -a /etc/hosts >/dev/null
fi

if ! getent passwd ops >/dev/null; then
  sudo useradd --create-home --shell /bin/bash ops
fi
echo 'ops:starport-ops' | sudo chpasswd

# Start with no keys and no copy of the manifest for ops.
sudo rm -rf /home/ops/.ssh /home/ops/flight-manifest.txt

# The Ubuntu cloud image turns password login off in
# /etc/ssh/sshd_config.d/60-cloudimg-settings.conf. sshd uses the first value
# it reads, and it reads this file first.
printf 'PasswordAuthentication yes\n' | sudo tee /etc/ssh/sshd_config.d/10-lab-password.conf >/dev/null
sudo sshd -t
sudo systemctl restart ssh
