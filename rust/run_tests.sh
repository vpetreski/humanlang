#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

cargo build --release --quiet
python3 ../run_tests.py target/release/humanlang
