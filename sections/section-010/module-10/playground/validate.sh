#!/usr/bin/env bash
# Checks that the playground is ready. Grades nothing.
set -euo pipefail
test -f /srv/lab-repo/Packages
dpkg-query -W -f='${Status}' starport-chronometer | grep -q "install ok installed"
