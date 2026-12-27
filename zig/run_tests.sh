#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

zig build -Doptimize=ReleaseSafe
python3 ../run_tests.py zig-out/bin/humanlang
