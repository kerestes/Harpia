#!/bin/bash
set -euo pipefail

if [[ "$(uname -s 2>/dev/null || true)" != "Linux" ]]; then
    printf '%s\n' 'Harpia install.sh is Linux only; no action was taken.' >&2
    exit 1
fi

mode="${1:-}"
if [[ "$mode" != "--dry-run" && "$mode" != "--apply" ]]; then
    printf '%s\n' 'Usage: install.sh --dry-run | install.sh --apply' >&2
    exit 2
fi

python_bin=""
python_diagnostic=""
for candidate in python3 python3.15 python3.14 python3.13 python3.12 python3.11; do
    if ! command -v "$candidate" >/dev/null 2>&1; then
        continue
    fi
    candidate_diagnostic=$("$candidate" -B -c '
import sys

if not ((3, 11) <= sys.version_info[:2] < (3, 16)):
    print("Python 3.11-3.15 is required; found " + sys.version.split()[0])
    raise SystemExit(1)
try:
    import venv
except ImportError:
    print("Python venv support is unavailable; install the distribution venv package and rerun this command")
    raise SystemExit(1)
' 2>&1) || {
        python_diagnostic="$candidate: $candidate_diagnostic"
        continue
    }
    python_bin=$(command -v "$candidate")
    break
done
if [[ -z "$python_bin" ]]; then
    printf '%s\n' 'A compatible Python 3.11-3.15 interpreter with the venv module is required; install it using your Linux distribution, then rerun this command.' >&2
    if [[ -n "$python_diagnostic" ]]; then
        printf '%s\n' "$python_diagnostic" >&2
    fi
    exit 1
fi

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$script_dir/src${PYTHONPATH:+:$PYTHONPATH}"
if [[ "$mode" == "--dry-run" ]]; then
    PYTHONDONTWRITEBYTECODE=1 exec "$python_bin" -B -m harpia.install.cli --dry-run "${@:2}"
fi
PYTHONDONTWRITEBYTECODE=1 exec "$python_bin" -B -m harpia.install.installer --apply --repo-root "$script_dir" "${@:2}"
