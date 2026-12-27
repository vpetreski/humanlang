#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

ocamlopt -o humanlang humanlang.ml
python3 ../run_tests.py ./humanlang
