#!/usr/bin/env bash
set -euo pipefail

echo "=== Environment Check (G1) ==="
uname -a
docker --version
docker compose version

if [ -f /sys/fs/cgroup/cgroup.controllers ]; then
  echo "cgroup v2: ENABLED ($(cat /sys/fs/cgroup/cgroup.controllers))"
else
  echo "ERROR: cgroup v2 unified hierarchy not found at /sys/fs/cgroup/cgroup.controllers"
  exit 1
fi

python3 --version
