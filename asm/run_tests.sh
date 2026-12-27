#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

cc -o humanlang humanlang.s
python3 ../run_tests.py ./humanlang
