#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

npm ci --silent
python3 ../run_tests.py node_modules/.bin/tsx humanlang.ts
