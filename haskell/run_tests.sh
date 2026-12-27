#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

ghc -O2 -o humanlang Main.hs
python3 ../run_tests.py ./humanlang
