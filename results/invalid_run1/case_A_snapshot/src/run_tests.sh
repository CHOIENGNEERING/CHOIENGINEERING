#!/usr/bin/env bash
# Run the whole suite. No third-party dependency: unittest only.
set -euo pipefail
cd "$(dirname "$0")"
exec python3 -m unittest discover -s tests -t . "$@"
