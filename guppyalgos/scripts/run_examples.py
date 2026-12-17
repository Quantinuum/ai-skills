#!/usr/bin/env python3
"""Run standalone examples in fresh processes and save machine-readable evidence."""

import argparse
import importlib.metadata
import json
import math
import os
import signal
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def run_with_timeout(command, *, cwd, env, timeout):
    """Bound an example and terminate its compiler/simulator process group."""
    process = subprocess.Popen(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True,
                               start_new_session=(os.name == "posix"))
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            # Windows does not provide killpg; taskkill /T includes descendants.
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           capture_output=True, timeout=5, check=False)
            if process.poll() is None:
                process.kill()
        stdout, stderr = process.communicate(timeout=5)
        raise subprocess.TimeoutExpired(command, timeout, output=stdout, stderr=stderr) from None
    return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern", action="append", help="Glob under examples/; repeat for several groups")
    parser.add_argument("--timeout", type=float, default=180, help="Seconds per example")
    parser.add_argument("--output", type=Path, default=None,
                        help="Evidence JSON path (default: unique directory under the system temporary directory)")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be finite and positive")
    if sys.flags.optimize:
        parser.error("Run without -O or PYTHONOPTIMIZE: examples require assertions")
    root = Path(__file__).resolve().parents[1]
    paths = sorted({p for pattern in (args.pattern or ["*.py"])
                    for p in (root / "examples").glob(pattern)})
    paths = [p for p in paths if not p.name.startswith("_")]
    if not paths:
        parser.error("No examples matched")
    versions = {}
    for package in ("guppyalgos", "guppylang", "selene-sim", "zixy", "numpy", "scipy"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    source = None
    try:
        direct_url = importlib.metadata.distribution("guppyalgos").read_text("direct_url.json")
        if direct_url:
            source = json.loads(direct_url)
    except importlib.metadata.PackageNotFoundError:
        pass
    environment = os.environ.copy()
    cache = Path(tempfile.gettempdir()) / "guppyalgos-skill-validation"
    environment.setdefault("ZIG_GLOBAL_CACHE_DIR", str(cache / "zig-global"))
    environment.setdefault("ZIG_LOCAL_CACHE_DIR", str(cache / "zig-local"))
    records = []
    for path in paths:
        started = time.monotonic()
        try:
            process = run_with_timeout([sys.executable, str(path)], cwd=root,
                env=environment, timeout=args.timeout)
            status = "passed" if process.returncode == 0 else "failed"
            record = {"example": str(path.relative_to(root)), "status": status,
                      "exit_code": process.returncode, "stdout": process.stdout,
                      "stderr": process.stderr}
        except subprocess.TimeoutExpired as error:
            def decode(value):
                return value.decode(errors="replace") if isinstance(value, bytes) else value
            record = {"example": str(path.relative_to(root)), "status": "timeout",
                      "stdout": decode(error.stdout), "stderr": decode(error.stderr)}
        record["elapsed_seconds"] = round(time.monotonic() - started, 3)
        records.append(record)
        print(f"{record['status']:7} {record['example']} ({record['elapsed_seconds']}s)", flush=True)
    output = (args.output.expanduser().resolve() if args.output is not None
              else Path(tempfile.mkdtemp(prefix="guppyalgos-results-")) / "results.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"python": sys.version, "versions": versions,
        "guppyalgos_source": source, "examples": records, "note": "A passed script means its embedded checks passed; consult the example index for their scope."}, indent=2) + "\n")
    print(f"Evidence: {output}")
    return 0 if all(r["status"] == "passed" for r in records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
