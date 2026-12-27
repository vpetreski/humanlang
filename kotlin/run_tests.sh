#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

kotlinc humanlang.kt -include-runtime -d humanlang.jar
python3 ../run_tests.py java -jar humanlang.jar
