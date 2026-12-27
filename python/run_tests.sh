#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

python3 ../run_tests.py python3 humanlang.py
