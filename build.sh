#!/usr/bin/env bash
# this_file: build.sh
# Check html22text and build the package into dist/.
# Usage: ./build.sh [all|test|package]   (default: all)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

target="${1:-all}"
case "$target" in
  all | test | package) ;;
  *) echo "usage: $0 [all|test|package]" >&2; exit 2 ;;
esac

if [[ "$target" != package ]]; then
  uv run ruff format --check src tests
  uv run ruff check
  uv run mypy
  uv run pytest --cov
fi
if [[ "$target" != test ]]; then
  rm -rf dist
  uv build
  uvx twine check --strict dist/*
fi
