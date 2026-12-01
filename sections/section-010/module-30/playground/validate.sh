#!/usr/bin/env bash
# Checks that the playground is ready. Grades nothing.
set -euo pipefail
timeout 3 bash -c '</dev/tcp/10.30.1.20/22'
test -d /home/student/.ssh
