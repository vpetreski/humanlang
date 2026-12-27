#!/usr/bin/env python3
"""Run tests.yaml against one humanlang implementation.

Usage: run_tests.py COMMAND [ARG...]

COMMAND is how to start the interpreter; the path of a .hl file is appended to
it. A case passes when stdout matches the expected output byte for byte and:

- without error_line, the interpreter exits 0;
- with "error_line: N", it exits with another status and the first line of
  stderr starts with "Error on line N: ". The description is not compared.

Needs only Python 3.
"""

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TESTS = Path(__file__).resolve().parent / "tests.yaml"
TIMEOUT_SECONDS = 30


def load_cases(path):
    """Parse the subset of YAML that tests.yaml uses.

    Raises ValueError on any other construct, so that a case can never be
    skipped or cut short without notice.
    """
    lines = path.read_text(encoding="utf-8").split("\n")
    cases = []
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        text = line.strip()
        if not text or text.startswith("#") or text == "tests:" or line.startswith("version:"):
            continue
        if line.startswith('  - name: "') and line.endswith('"'):
            cases.append({"name": line[len('  - name: "'):-1]})
            continue
        key, _, value = text.partition(": ")
        if cases and line == f"    error_line: {value}" and value.isdigit():
            cases[-1]["error_line"] = int(value)
            continue
        if not cases or line != f"    {key}: {value}" or key not in ("program", "output") or value != "|":
            raise ValueError(f"{path.name}:{i}: cannot parse {line!r}")
        block = []
        while i < len(lines) and (not lines[i].strip() or lines[i].startswith(" " * 6)):
            block.append(lines[i][6:])
            i += 1
        while block and not block[-1]:
            block.pop()
        cases[-1][key] = "".join(f"{item}\n" for item in block)
    for case in cases:
        if "program" not in case or "output" not in case:
            raise ValueError(f"{path.name}: case {case['name']!r} needs a program and an output")
    return cases


def run_case(command, directory, number, case):
    """Return None when the case passes, else a description of the failure."""
    program = Path(directory, f"{number}.hl")
    program.write_bytes(case["program"].encode())
    try:
        result = subprocess.run([*command, str(program)], capture_output=True, timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return f"no result after {TIMEOUT_SECONDS} s"
    line = case.get("error_line")
    if line is None:
        expected_end, ended_well = "exit status 0", result.returncode == 0
    else:
        prefix = f"Error on line {line}: "
        expected_end = f"a positive exit status, stderr: {prefix!r}..."
        ended_well = result.returncode > 0 and result.stderr.startswith(prefix.encode())
    if ended_well and result.stdout == case["output"].encode():
        return None
    return (
        f"expected: {case['output']!r}\n"
        f"          {expected_end}\n"
        f"actual:   {result.stdout.decode(errors='replace')!r}\n"
        f"exit status {result.returncode}, stderr: {result.stderr.decode(errors='replace').strip()!r}"
    )


def main():
    command = sys.argv[1:]
    if not command:
        sys.exit(__doc__)
    cases = load_cases(TESTS)
    with tempfile.TemporaryDirectory() as directory, ThreadPoolExecutor(os.cpu_count()) as pool:
        results = list(pool.map(lambda job: run_case(command, directory, *job), enumerate(cases)))
    failed = 0
    for case, failure in zip(cases, results):
        if failure is not None:
            failed += 1
            print(f"FAIL: {case['name']}")
            print("  " + failure.replace("\n", "\n  "))
    print(f"{len(cases) - failed}/{len(cases)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
