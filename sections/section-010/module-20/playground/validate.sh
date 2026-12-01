#!/usr/bin/env bash
# Checks that the playground is ready. Grades nothing.
set -euo pipefail
test -e /dev/disk/by-id/virtio-cargo-disk
